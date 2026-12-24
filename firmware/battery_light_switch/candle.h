#pragma once
// Battery light switch: candle flicker shared by all candle effects of base.yaml.
// Soft wobble of 3 to 5 Hz, short dips, slow drift. Adapted from an MIT-licensed project (see LICENSE).
// The effects call candle_step() every 30 ms; the presets and the custom settings only differ
// in the values of CandleSettings.

#include <cmath>
#include "esphome/core/helpers.h"
#include "esphome/components/light/light_state.h"
#include "esphome/components/output/float_output.h"

namespace battery_light_switch {

// Brightness set in HA (0 to 1) to PWM level. The eye judges brightness roughly logarithmically: with a linear
// level almost nothing seems to change between 100 and 15 %. Squared, the slider feels even; the offset keeps
// the LEDs lit at 1 %. (A square instead of powf() saves 2 kB of flash.)
inline float dim_curve(float brightness) {
  return brightness <= 0.0f ? 0.0f : 0.003f + 0.997f * brightness * brightness;
}

struct CandleSettings {
  float strength;    // 0 to 1, variation around the base level
  float jitter;      // 0 to 1, low = calm and sluggish, high = jumpy
  float speed;       // 1.0 = the flame picks a new target every 90 to 240 ms
  float dip_chance;  // 0 to 1, chance of a short dip per new target
  float dip_depth;   // 0 to 1, how far a dip drops the level
};

// Next level of the flame, 0 to 1. One flame for all effects: only one effect runs at a time.
inline float candle_level(const CandleSettings &s) {
  static float cur = 0.7f, tgt = 0.7f, base = 0.7f, hold = 0.0f;
  base += (esphome::random_float() - 0.5f) * 0.02f;
  base = esphome::clamp(base, 0.45f, 0.85f);
  hold -= s.speed;
  if (hold <= 0.0f) {
    tgt = esphome::clamp(base + (esphome::random_float() - 0.5f) * 2.0f * s.strength, 0.08f, 1.0f);
    hold = 3 + esphome::random_uint32() % 6;
    if (esphome::random_float() < s.dip_chance)
      cur *= 1.0f - s.dip_depth;
  }
  cur += (tgt - cur) * s.jitter;
  return cur * cur;  // squared, so the variation is visible to the eye
}

// One step of a candle effect. Writes straight to the PWM output, so no state is reported to HA.
// Without "dimming and effects" the light stays at full output.
inline void candle_step(esphome::output::FloatOutput *out, esphome::light::LightState *light, bool dimming,
                        const CandleSettings &s) {
  if (!dimming) {
    out->set_level(1.0f);
    return;
  }
  out->set_level(candle_level(s) * dim_curve(light->current_values.get_brightness()));
}

// Percent value of a number entity as 0 to 1, or the fallback while it has no state yet.
inline float percent(float value, float fallback) { return std::isnan(value) ? fallback : value / 100.0f; }

}  // namespace battery_light_switch
