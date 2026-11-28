#include <algorithm>
#include <chrono>
#include <cmath>
#include <csignal>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <fcntl.h>
#include <iostream>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include "httplib.h"
#include "json.hpp"

using json = nlohmann::json;
constexpr int rate = 24000;
constexpr int chunk = 320;

double seconds() {
    timespec stamp{};
    clock_gettime(CLOCK_MONOTONIC, &stamp);
    return stamp.tv_sec + stamp.tv_nsec / 1e9;
}

class Child {
public:
    Child(const char *path, const std::string &arg) {
        int input[2], output[2];
        if (pipe2(input, O_CLOEXEC) != 0 || pipe2(output, O_CLOEXEC) != 0) throw std::runtime_error("pipe failed");
        const auto parent = getpid();
        pid = fork();
        if (pid < 0) throw std::runtime_error("fork failed");
        if (!pid) {
            if (prctl(PR_SET_PDEATHSIG, SIGKILL) || getppid() != parent) _exit(126);
            dup2(input[0], STDIN_FILENO);
            dup2(output[1], STDOUT_FILENO);
            if (arg.empty()) execl(path, path, nullptr);
            else execl(path, path, arg.c_str(), nullptr);
            _exit(127);
        }
        close(input[0]);
        close(output[1]);
        writer = fdopen(input[1], "wb");
        reader = fdopen(output[0], "r");
        if (!writer || !reader) throw std::runtime_error("Unable to open process channels");
    }
    Child(const Child &) = delete;
    Child &operator=(const Child &) = delete;
    ~Child() {
        if (writer) fclose(writer);
        if (reader) fclose(reader);
        if (pid > 0) { kill(pid, SIGTERM); waitpid(pid, nullptr, 0); }
    }
    std::string line() {
        char buf[16384];
        if (!fgets(buf, sizeof(buf), reader)) throw std::runtime_error("Worker stopped before replying");
        return buf;
    }
    void send(const void *data, size_t count) {
        if (fwrite(data, 1, count, writer) != count || fflush(writer) != 0) {
            throw std::runtime_error("Worker input write failed");
        }
    }
    json invoke(const json &msg) {
        const auto wire = msg.dump() + "\n";
        send(wire.data(), wire.size());
        return json::parse(line());
    }
    void wait() {
        fclose(writer);
        writer = nullptr;
        int status;
        if (waitpid(pid, &status, 0) != pid) throw std::runtime_error("Worker wait failed");
        pid = -1;
        if (!WIFEXITED(status) || WEXITSTATUS(status)) throw std::runtime_error("Worker failed");
    }

private:
    pid_t pid = -1;
    FILE *writer = nullptr;
    FILE *reader = nullptr;
};

std::string native_worker(const char *name) {
    const char *directory = std::getenv("SORA_VOICE_BIN_DIR");
    if (!directory || !*directory) throw std::runtime_error("Missing voice binary directory");
    return std::string(directory) + "/" + name;
}

std::string decode64(const std::string &in) {
    const std::string alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string out;
    uint32_t value = 0;
    int bits = 0;
    for (char c : in) {
        if (c == '=') break;
        const auto pos = alphabet.find(c);
        if (pos == std::string::npos) throw std::runtime_error("Invalid PCM encoding");
        value = (value << 6) | pos;
        bits += 6;
        if (bits >= 8) {
            bits -= 8;
            out.push_back(static_cast<char>((value >> bits) & 0xff));
        }
    }
    return out;
}

json speak(const std::string &reply, int port, bool silent = false, int buffer_ms = 500) {
    char cwd[1024];
    if (!getcwd(cwd, sizeof(cwd))) throw std::runtime_error("Working directory unavailable");
    std::unique_ptr<Child> player;
    if (!silent) {
        player = std::make_unique<Child>(native_worker("libvoice_player.so").c_str(), "");
        if (player->line().rfind("READY ", 0)) throw std::runtime_error("AAudio did not open");
    }
    const auto request = json{{"model", "sopro"}, {"input", reply}, {"voice_ref", std::string(cwd) + "/reference.wav"},
        {"stream_format", "sse"}, {"response_format", "pcm"},
        {"options", {{"language", "en"}, {"seed", 9000}}}}.dump();
    httplib::Client client("127.0.0.1", port);
    client.set_connection_timeout(2);
    client.set_read_timeout(30);
    std::string pending, audio;
    size_t sent = 0;
    bool done = false;
    const double began = seconds();
    double first_pcm = -1;
    auto response = client.Post("/v1/audio/speech", request.size(),
        [&](size_t offset, size_t length, httplib::DataSink &sink) {
            return sink.write(request.data() + offset, length);
        }, "application/json", [&](const char *data, size_t size) {
            pending.append(data, size);
            if (pending.size() > 600000) throw std::runtime_error("Speech event too large");
            for (size_t newline; (newline = pending.find('\n')) != std::string::npos;) {
                auto line = pending.substr(0, newline);
                pending.erase(0, newline + 1);
                if (line.rfind("data: ", 0) || line.rfind("data: [DONE]", 0) == 0) continue;
                auto event = json::parse(line.substr(6));
                if (event.at("type") == "speech.audio.done") { done = true; continue; }
                if (event.at("type") != "speech.audio.delta" || event.value("sample_rate", rate) != rate ||
                    event.value("channels", 1) != 1) throw std::runtime_error("Unexpected speech stream event");
                auto pcm = decode64(event.at("audio"));
                if (pcm.empty() || pcm.size() % 2 || audio.size() + pcm.size() > 30 * rate * 2) {
                    throw std::runtime_error("Invalid speech PCM");
                }
                if (first_pcm < 0) first_pcm = seconds() - began;
                audio += pcm;
                if (player && (sent || audio.size() >= rate * 2 * buffer_ms / 1000)) {
                    player->send(audio.data() + sent, audio.size() - sent);
                    sent = audio.size();
                }
            }
            return true;
        });
    if (!response || response->status != 200 || !done || audio.empty()) {
        throw std::runtime_error("Sopro did not produce a complete reply");
    }
    if (silent) return {{"first_pcm_s", first_pcm}, {"elapsed_s", seconds() - began}};
    if (sent != audio.size()) player->send(audio.data() + sent, audio.size() - sent);
    player->wait();
    const auto first = player->line(), end = player->line();
    long long frame_ns;
    int frames, underruns, device;
    if (sscanf(first.c_str(), "FIRST_FRAME %lld", &frame_ns) != 1 ||
        sscanf(end.c_str(), "DONE %d %d %d", &frames, &underruns, &device) != 3 ||
        device != 3 || frames * 2 != static_cast<int>(audio.size())) {
        throw std::runtime_error("Motorola speaker playback did not drain");
    }
    double offset = -1;
    for (size_t start = 0; start + 960 <= audio.size(); start += 960) {
        double power = 0;
        for (size_t index = start; index < start + 960; index += 2) {
            int16_t sample = static_cast<uint8_t>(audio[index]) | static_cast<uint8_t>(audio[index + 1]) << 8;
            power += double(sample) * sample;
        }
        if (power / 480 > std::pow(32768 * .005, 2)) {
            offset = start / (2.0 * rate);
            break;
        }
    }
    if (offset < 0) throw std::runtime_error("Sopro PCM had no speech-level onset");
    uint64_t fingerprint = 14695981039346656037ULL;
    for (unsigned char sample : audio) {
        fingerprint ^= sample;
        fingerprint *= 1099511628211ULL;
    }
    return {{"pcm_fnv1a64", std::to_string(fingerprint)}, {"pcm_bytes", audio.size()},
            {"buffer_ms", buffer_ms}, {"speaker_onset", frame_ns / 1e9 + offset}, {"speech_request_to_first_pcm_s", first_pcm},
            {"speech_requested_at", began},
            {"audio_s", frames / double(rate)}, {"android_output_device_id", device}, {"underruns", underruns}};
}

int main(int argc, char **argv) {
    std::signal(SIGPIPE, SIG_IGN);
    try {
        if (argc != 3) throw std::runtime_error("Expected Sopro port and warmup mode");
        const int port = std::stoi(argv[1]);
        std::string token, nonce;
        if (!std::getline(std::cin, token) || token.empty() || !std::getline(std::cin, nonce) || nonce.size() != 32) {
            throw std::runtime_error("Disposable session credentials missing");
        }
        httplib::Client app("127.0.0.1", 5001);
        app.set_connection_timeout(2);
        app.set_read_timeout(5);
        const httplib::Headers headers{{"Authorization", "Bearer " + token}};
        const auto get_history = [&]() {
            const auto response = app.Get("/api/chat/history", headers);
            if (!response || response->status != 200) throw std::runtime_error("Android history unavailable");
            auto result = json::parse(response->body);
            if (!result.is_array()) throw std::runtime_error("Invalid Android history");
            return result;
        };

        std::unique_ptr<Child> asr;
        const auto start_asr = [&]() {
            asr = std::make_unique<Child>(native_worker("libvoice_asr.so").c_str(), "whisper.bin");
            if (!json::parse(asr->line()).at("ready").get<bool>()) throw std::runtime_error("Android ASR did not start");
        };
        start_asr();
        (void) asr->invoke({{"file", "favorite-color.pcm"}, {"start", 0}, {"count", 61233}});

        if (std::string(argv[2]) == "warm") {
            auto event = speak("Hi.", port, true);
            event["result"] = "silent_warmup";
            std::cout << event.dump() << std::endl;
        }

        std::mutex turn;
        httplib::Server server;
        server.set_payload_max_length(320000);
        server.set_read_timeout(5);
        server.set_write_timeout(55);
        server.Get("/ready", [](const auto &, auto &response) { response.set_content("ready", "text/plain"); });
        server.Get("/session", [&](const auto &request, auto &response) {
            response.status = request.get_header_value("X-Sora-Probe") == nonce ? 204 : 403;
        });
        server.Post("/playback-test", [&](const auto &request, auto &response) {
            if (request.get_header_value("X-Sora-Probe") != nonce) { response.status = 403; return; }
            const std::unique_lock<std::mutex> lock(turn, std::try_to_lock);
            if (!lock.owns_lock()) { response.status = 409; return; }
            try {
                const auto body = json::parse(request.body);
                const int buffer_ms = body.at("buffer_ms");
                const int fixture = body.at("fixture");
                if ((buffer_ms != 250 && buffer_ms != 500 && buffer_ms != 750) || fixture < 0 || fixture > 2) {
                    response.status = 400;
                    return;
                }
                const std::vector<std::string> phrases{
                    "Hey, take your time. I'm right here with you.",
                    "Wait, you did it? Oh, I'm so proud of you!",
                    "You saved me a cookie? Okay, you're my favorite today."
                };
                const double started = seconds();
                auto result = speak(phrases[fixture], port, false, buffer_ms);
                result["request_to_speaker_s"] = result.at("speaker_onset").get<double>() - started;
                result["first_pcm_to_speaker_s"] = result.at("speaker_onset").get<double>()
                    - result.at("speech_requested_at").get<double>()
                    - result.at("speech_request_to_first_pcm_s").get<double>();
                result.erase("speaker_onset");
                result.erase("speech_requested_at");
                result["fixture"] = fixture;
                response.set_content(result.dump(), "application/json");
            } catch (const std::exception &) {
                response.status = 502;
            }
        });
        server.Post("/utterance", [&](const auto &request, auto &response) {
            const double arrived = seconds();
            if (request.get_header_value("X-Sora-Probe") != nonce) { response.status = 403; return; }
            const std::unique_lock<std::mutex> lock(turn, std::try_to_lock);
            if (!lock.owns_lock()) { response.status = 409; return; }
            try {
                const auto stamp = request.get_header_value("X-Sora-Release-Ns");
                const auto release_ns = std::stoll(stamp);
                const double release = release_ns / 1e9;
                const auto &body = request.body;
                if (release > arrived || arrived - release > 5 || body.size() < 4800 || body.size() > 320000 || body.size() % 2) {
                    response.status = 400;
                    return;
                }
                int voiced = 0;
                for (size_t start = 0; start + 640 <= body.size(); start += 640) {
                    double power = 0;
                    for (size_t index = start; index < start + 640; index += 2) {
                        int16_t sample = static_cast<uint8_t>(body[index]) | static_cast<uint8_t>(body[index + 1]) << 8;
                        power += double(sample) * sample;
                    }
                    if (power / 320 > std::pow(32768 * .006, 2)) ++voiced;
                }
                if (voiced < 6) {
                    std::cout << json{{"result", "no_speech"}, {"capture_s", body.size() / 32000.0}}.dump() << std::endl;
                    response.status = 422;
                    return;
                }

                const double asr_start = seconds();
                std::string text;
                try {
                    if (!asr) start_asr();
                    struct RemovedClip { ~RemovedClip() { unlink("utterance.pcm"); } } clip;
                    std::ofstream file("utterance.pcm", std::ios::binary);
                    file.write(body.data(), body.size());
                    file.close();
                    if (!file) throw std::runtime_error("Temporary capture failed");
                    text = asr->invoke({{"file", "utterance.pcm"}, {"start", 0}, {"count", body.size() / 2}}).at("transcript");
                } catch (const std::exception &) {
                    asr.reset();
                    response.status = 422;
                    return;
                }
                const double asr_end = seconds();
                const auto post = app.Post("/api/chat", headers,
                    json{{"text", text}, {"turn_complete", true}, {"voice_reply", true}}.dump(), "application/json");
                if (!post || post->status != 200) throw std::runtime_error("Android chat refused voice turn");
                const auto ack = json::parse(post->body);
                const auto id = ack.at("msg_id").get<std::string>() + "_reply";
                std::string reply;
                for (const double deadline = seconds() + 30; seconds() < deadline;) {
                    for (const auto &item : get_history()) {
                        if (item.at("id") == id && item.at("role") == "assistant") {
                            reply = item.at("text").get<std::string>();
                            break;
                        }
                    }
                    if (!reply.empty()) break;
                    std::this_thread::sleep_for(std::chrono::milliseconds(50));
                }
                if (reply.empty() || reply.rfind("I couldn't connect to the model service", 0) == 0 ||
                    reply.rfind("I haven't configured my models", 0) == 0 ||
                    reply.rfind("I ran into a small issue", 0) == 0) throw std::runtime_error("No usable chat reply");
                const double chat_end = seconds();
                auto result = speak(reply, port);
                result["release_to_speaker_s"] = result.at("speaker_onset").get<double>() - release;
                const double speech_requested_at = result.at("speech_requested_at");
                result["chat_to_speech_request_s"] = speech_requested_at - chat_end;
                result["first_pcm_to_speaker_s"] = result.at("speaker_onset").get<double>()
                    - speech_requested_at - result.at("speech_request_to_first_pcm_s").get<double>();
                result.erase("speaker_onset");
                result.erase("speech_requested_at");
                result["release_monotonic_ns"] = release_ns;
                result["release_plugged"] = nullptr;
                const auto plugged = request.get_header_value("X-Sora-Release-Plugged");
                if (!plugged.empty() && plugged.size() <= 2 &&
                    plugged.find_first_not_of("0123456789") == std::string::npos && std::stoi(plugged) <= 15) {
                    result["release_plugged"] = std::stoi(plugged);
                }
                result["asr_s"] = asr_end - asr_start;
                result["release_to_asr_start_s"] = asr_start - release;
                result["chat_s"] = chat_end - asr_end;
                result["capture_s"] = body.size() / 32000.0;
                result["history_messages"] = get_history().size();
                result["result"] = "played";
                result["input"] = request.get_header_value("X-Sora-Fixture") == "replay" ? "synthetic_replay" : "android_recorder";
                result["recognized_fixture"] = text == "My favorite color is blue." || text == "My favorite color is blue";
                const auto metrics = result.dump();
                std::cout << metrics << std::endl;
                std::ofstream trace("voice-turns.jsonl", std::ios::app);
                trace << metrics << '\n';
                trace.close();
                if (!trace) std::cerr << "Could not save voice timing" << std::endl;
                response.set_content("played", "text/plain");
            } catch (const std::exception &error) {
                std::cerr << error.what() << std::endl;
                response.status = 502;
            }
        });
        if (!server.listen("127.0.0.1", 18682)) throw std::runtime_error("Probe listener failed");
    } catch (const std::exception &error) {
        std::cerr << error.what() << std::endl;
        return 1;
    }
}
