// Offline diagnostic only; same approved Whisper library/weights, bounded context experiment.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
#include "whisper.h"
#include "json.hpp"
using json=nlohmann::json;
int main(int argc,char**argv) {
    try {
        if(argc!=2)throw std::runtime_error("Expected diagnostic model path");
        auto config=whisper_context_default_params();config.use_gpu=false;
        std::unique_ptr<whisper_context,decltype(&whisper_free)> ctx(whisper_init_from_file_with_params(argv[1],config),whisper_free);
        if(!ctx)throw std::runtime_error("Diagnostic model unavailable");
        std::cout<<"{\"ready\":true}"<<std::endl;
        for(std::string line;std::getline(std::cin,line);) {
            auto request=json::parse(line);int count=request.at("count"),floor=request.value("context_floor",512);
            if(count<=0 || count>320000 || (floor!=256 && floor!=512))throw std::runtime_error("Invalid diagnostic range/context");
            std::vector<int16_t> pcm(count);std::ifstream input(request.at("file").get<std::string>(),std::ios::binary);
            if(!input.read(reinterpret_cast<char*>(pcm.data()),count*2))throw std::runtime_error("Incomplete diagnostic input");
            std::vector<float> samples(count);std::transform(pcm.begin(),pcm.end(),samples.begin(),[](int16_t x){return x/32768.0f;});
            auto params=whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
            params.n_threads=4;params.language="en";params.no_context=true;
            params.print_progress=params.print_timestamps=params.print_realtime=false;params.temperature_inc=0;
            params.audio_ctx=std::min(1500,std::max(floor,(count+319)/320+24));
            if(whisper_full(ctx.get(),params,samples.data(),count)!=0)throw std::runtime_error("Diagnostic decoding failed");
            std::string text;for(int i=0;i<whisper_full_n_segments(ctx.get());i++)text+=whisper_full_get_segment_text(ctx.get(),i);
            std::cout<<json{{"transcript",text},{"audio_context",params.audio_ctx}}.dump()<<std::endl;
        }
    }catch(const std::exception&){std::cerr<<"Diagnostic worker stopped"<<std::endl;return 1;}
}
