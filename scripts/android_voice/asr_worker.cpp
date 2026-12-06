// Phone ASR worker. Keep the approved bridge's JSON-lines protocol unchanged.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
#include "whisper.h"
#include "json.hpp"

#ifndef SORA_ASR_CONTEXT_FLOOR
#define SORA_ASR_CONTEXT_FLOOR 512
#endif
static_assert(SORA_ASR_CONTEXT_FLOOR == 512 || SORA_ASR_CONTEXT_FLOOR == 256,
              "Only separately qualified recognition windows are supported");
using json = nlohmann::json;

int main(int argc, char **argv) {
    try {
        if (argc != 2) throw std::runtime_error("Expected Whisper model path");
        auto config = whisper_context_default_params();
        config.use_gpu = false;
        std::unique_ptr<whisper_context, decltype(&whisper_free)> context(
            whisper_init_from_file_with_params(argv[1], config), whisper_free);
        if (!context) throw std::runtime_error("Whisper weights did not load");
        std::cout << "{\"ready\":true}" << std::endl;
        for (std::string line; std::getline(std::cin, line);) {
            const auto input = json::parse(line);
            const int start = input.at("start"), count = input.at("count");
            if (start < 0 || count <= 0 || count > 20 * 16000) throw std::runtime_error("Invalid capture range");
            std::ifstream audio(input.at("file").get<std::string>(), std::ios::binary);
            std::vector<int16_t> pcm(count);
            if (!audio.seekg(static_cast<std::streamoff>(start) * 2) || !audio.read(reinterpret_cast<char *>(pcm.data()), count * 2))
                throw std::runtime_error("Whisper input file was incomplete");
            std::vector<float> floats(count);
            std::transform(pcm.begin(), pcm.end(), floats.begin(), [](int16_t x) { return x / 32768.0f; });
            auto params = whisper_full_default_params(WHISPER_SAMPLING_GREEDY);
            params.n_threads = 4; params.language = "en"; params.no_context = true;
            params.print_progress = params.print_timestamps = params.print_realtime = false;
            params.temperature_inc = 0;
            params.audio_ctx = std::min(1500, std::max(SORA_ASR_CONTEXT_FLOOR, (count + 319) / 320 + 24));
            if (whisper_full(context.get(), params, floats.data(), count) != 0)
                throw std::runtime_error("Whisper failed to transcribe the sample");
            std::string result;
            for (int i = 0; i < whisper_full_n_segments(context.get()); ++i)
                result += whisper_full_get_segment_text(context.get(), i);
            if (result.find_first_not_of(" \r\n\t") == std::string::npos)
                throw std::runtime_error("Whisper did not recognize speech");
            result.erase(0, result.find_first_not_of(" \r\n\t"));
            result.erase(result.find_last_not_of(" \r\n\t") + 1);
            std::cout << json{{"transcript", result}}.dump() << std::endl;
        }
    } catch (const std::exception &error) {
        std::cerr << error.what() << std::endl;
        return 1;
    }
}
