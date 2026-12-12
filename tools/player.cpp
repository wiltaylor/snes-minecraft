// A single-cartridge libretro frontend. No filesystem or BIOS is needed.
// Memory is fixed for the lifetime of the WebAssembly instance, so JS can
// retain typed array views of the screen, sound buffer and battery RAM.
#include <emscripten/emscripten.h>
#include <libretro.h>
#include <algorithm>
#include <cstdint>
#include <cstring>

namespace {
uint8_t rom[4 * 1024 * 1024];
uint32_t rgba[224][256];
int16_t stereo[2048][2];
size_t frames;
uint16_t held;
retro_system_av_info av;

bool environment(unsigned cmd, void *data) {
    switch (cmd) {
        case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
        case RETRO_ENVIRONMENT_GET_CORE_ASSETS_DIRECTORY:
        case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:
            *static_cast<const char **>(data) = ".";
            return true;
        case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS:
            return true;
        case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:
            return *static_cast<retro_pixel_format *>(data) == RETRO_PIXEL_FORMAT_RGB565;
        case RETRO_ENVIRONMENT_GET_OVERSCAN:
            *static_cast<bool *>(data) = false;
            return true;
        case RETRO_ENVIRONMENT_GET_VARIABLE:
            static_cast<retro_variable *>(data)->value = nullptr;
            return false;
        default:
            return false;
    }
}

void video(const void *data, unsigned w, unsigned h, size_t pitch) {
    if (!data || w != 256 || h != 224) return;
    for (unsigned y = 0; y < h; ++y) {
        auto row = reinterpret_cast<const uint16_t *>(static_cast<const uint8_t *>(data) + y * pitch);
        for (unsigned x = 0; x < w; ++x) {
            unsigned r = row[x] >> 11, g = (row[x] >> 5) & 63, b = row[x] & 31;
            rgba[y][x] = 0xff000000 | ((b * 255 / 31) << 16) |
                         ((g * 255 / 63) << 8) | (r * 255 / 31);
        }
    }
}

size_t audio(const int16_t *data, size_t count) {
    const auto take = std::min(count, 2048 - frames);
    if (take) std::memcpy(stereo + frames, data, take * sizeof(stereo[0]));
    frames += take;
    return count;
}

int16_t input(unsigned port, unsigned device, unsigned, unsigned id) {
    if (port || device != RETRO_DEVICE_JOYPAD) return 0;
    if (id == RETRO_DEVICE_ID_JOYPAD_MASK) return held;
    return id < 16 ? (held >> id) & 1 : 0;
}
}

extern "C" {
EMSCRIPTEN_KEEPALIVE uint8_t *cartridge() { return rom; }
EMSCRIPTEN_KEEPALIVE bool boot() {
    retro_set_environment(environment);
    retro_set_video_refresh(video);
    retro_set_audio_sample_batch(audio);
    retro_set_audio_sample([](int16_t l, int16_t r) {
        const int16_t pair[] = {l, r};
        audio(pair, 1);
    });
    retro_set_input_poll([] {});
    retro_set_input_state(input);
    retro_init();
    const retro_game_info game = {"cairnlight.sfc", rom, sizeof rom, nullptr};
    if (!retro_load_game(&game)) return false;
    retro_get_system_av_info(&av);
    return retro_get_memory_size(RETRO_MEMORY_SAVE_RAM) == 131072;
}
EMSCRIPTEN_KEEPALIVE void *battery() { return retro_get_memory_data(RETRO_MEMORY_SAVE_RAM); }
EMSCRIPTEN_KEEPALIVE void *screen() { return rgba; }
EMSCRIPTEN_KEEPALIVE void *sound() { return stereo; }
EMSCRIPTEN_KEEPALIVE double fps() { return av.timing.fps; }
EMSCRIPTEN_KEEPALIVE double rate() { return av.timing.sample_rate; }
EMSCRIPTEN_KEEPALIVE size_t frame(uint16_t buttons) {
    held = buttons;
    frames = 0;
    retro_run();
    return frames;
}
EMSCRIPTEN_KEEPALIVE void restart() { retro_reset(); }
// Read the game's menus for the keyboard hints below the player.
// See scene, title_row and confirm in src/common.inc.
EMSCRIPTEN_KEEPALIVE unsigned scene() {
    return static_cast<const uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM))[0xaa];
}
EMSCRIPTEN_KEEPALIVE unsigned titleOption() {
    auto ram = static_cast<const uint8_t *>(retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    return ram[0x10e] ? 3 : ram[0x10a];
}
}
