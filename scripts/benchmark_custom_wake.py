"""Offline synthetic-only streaming smoke test for an explicitly supplied wake classifier.

Use the existing training environment; never downloads models or opens a microphone.
This is a classifier smoke test, not owner-voice or Android qualification.
"""
import argparse
import hashlib
import inspect
import json
from pathlib import Path
import time


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('model','feature-models','fixtures','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--probe-payload',type=Path,help='Fresh external directory for generated-only phone parity fixtures')
    args=parser.parse_args()
    import numpy as np
    import onnx
    import onnxruntime as ort
    ort.disable_telemetry_events()
    from openwakeword.model import Model
    from openwakeword.utils import AudioFeatures
    files=[args.model,args.feature_models/'melspectrogram.onnx',args.feature_models/'embedding_model.onnx']
    inventory=[]
    for path in files:
        model=onnx.load(str(path),load_external_data=False)
        if any(t.external_data for t in model.graph.initializer) or any(n.domain not in ('','ai.onnx') for n in model.graph.node):
            raise ValueError('Only self-contained standard ONNX graphs allowed')
        onnx.checker.check_model(model)
        inventory.append({'name':path.name,'size':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    parameters=inspect.signature(Model).parameters
    key='wakeword_model_paths' if 'wakeword_model_paths' in parameters else 'wakeword_models'
    feature_params=inspect.signature(AudioFeatures).parameters
    kwargs={key:[str(args.model)],'vad_threshold':0,'custom_verifier_models':{},'enable_speex_noise_suppression':False}
    if 'melspec_onnx_model_path' in feature_params:
        kwargs.update(melspec_onnx_model_path=str(files[1]),embedding_onnx_model_path=str(files[2]),ncpu=1)
    else:
        raise ValueError('Inspect this feature implementation before testing; no implicit downloads')
    manifest_bytes=(args.fixtures/'manifest.json').read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest()!='3bbae079ab5138a189d2b3bace9d0e0b070e434556fcb1814a244e69e8a0f07b':
        raise ValueError('Only the pinned Phase 52 generated fixture manifest is allowed; no personal recordings')
    manifest=json.loads(manifest_bytes)
    payload=args.probe_payload
    payload_files={}
    if payload:
        payload.mkdir(parents=True,exist_ok=False)
        def save(relative,data):
            dest=payload/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
            payload_files[relative]={'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}
        for path in files:save('models/'+path.name,path.read_bytes())
    results=[]
    for case in manifest['cases']:
        relative=Path(case['file'])
        if relative.is_absolute() or '..' in relative.parts or relative.parts[0]!='cases':
            raise ValueError('Invalid synthetic fixture path')
        path=args.fixtures/relative
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=manifest['files'][case['file']] or len(raw)%2 or len(raw)>32000*60:
            raise ValueError('Synthetic fixture checksum/size mismatch')
        pcm=np.frombuffer(raw,dtype='<i2')
        # New feature state per case: older package reset() does not reset its frontend.
        model=Model(**kwargs)
        if payload:
            warm=model.preprocessor.get_features(16).astype('<f4').tobytes()
            if 'warm_features.f32' not in payload_files:save('warm_features.f32',warm)
            elif payload_files['warm_features.f32']['sha256']!=hashlib.sha256(warm).hexdigest():
                raise ValueError('Non-deterministic initial features')
        scores=[];start=time.perf_counter()
        for offset in range(0,len(pcm),1280):
            frame=pcm[offset:offset+1280]
            if len(frame)<1280:frame=np.pad(frame,(0,1280-len(frame)))
            prediction=model.predict(frame)
            if set(prediction)!={args.model.stem}:raise ValueError('Unexpected prediction head')
            score=float(prediction[args.model.stem])
            if not np.isfinite(score) or not 0<=score<=1:raise ValueError('Invalid wake probability')
            scores.append(score)
        elapsed=time.perf_counter()-start
        if payload:
            save(case['file'],raw)
            save('golden/'+case['id']+'.f32',np.asarray(scores,dtype='<f4').tobytes())
        crossed=[i for i,s in enumerate(scores) if s>=0.5]
        results.append({'case':case['id'],'peak_score':max(scores,default=0),'frames_above_0_5':len(crossed),
            'first_crossing_seconds':(crossed[0]+1)*.08 if crossed else None,
            'audio_seconds':len(pcm)/16000,'decode_seconds':elapsed,'realtime_factor':elapsed/(len(pcm)/16000)})
    report={'model_inventory':inventory,'onnxruntime_version':ort.__version__,'telemetry_disabled':True,
        'microphone_opened':False,'personal_recordings_read':False,'automatic_downloads':False,
        'android_or_owner_acceptance_proven':False,'threshold_is_provisional':True,'cases':results}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    if payload:
        (payload/'manifest.json').write_text(json.dumps({'files':payload_files,'cases':manifest['cases'],'synthetic_only':True,
            'head':'models/'+args.model.name,'mel':'models/melspectrogram.onnx','embedding':'models/embedding_model.onnx'},indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
