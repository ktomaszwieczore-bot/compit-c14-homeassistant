#!/usr/bin/env python3
"""Offline tests: YAML structure, HA references and actual frame/queue C++ lambdas."""
import os
import pathlib
import re
import subprocess
import tempfile
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        keys = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=False)
            if key in keys:
                raise ValueError(f"Duplicate YAML key: {key}")
            keys.add(key)
        return super().construct_mapping(node, deep=deep)


for tag in ("!secret", "!lambda"):
    Loader.add_constructor(tag, lambda loader, node: loader.construct_scalar(node))


def read_yaml(path):
    return yaml.load((ROOT / path).read_text(encoding="utf-8"), Loader=Loader)


esp = read_yaml("esphome/c14.yaml")
read_yaml("esphome/secrets.example.yaml")
ha_scripts = read_yaml("homeassistant/scripts.yaml")
dashboard = read_yaml("homeassistant/dashboard.yaml")
assert esp["substitutions"]["enable_writes"] == "false"
assert esp["uart"][0]["rx_pin"] == "GPIO16"
assert esp["uart"][0]["tx_pin"] == "GPIO17"
assert esp["uart"][0]["baud_rate"] == 9600
actions = {f'esphome.{esp["esphome"]["name"]}_{a["action"]}': a["variables"]
           for a in esp["api"]["actions"]}
for name, script in ha_scripts.items():
    for step in script["sequence"]:
        assert step["action"] in actions, name
        assert set(step["data"]) == set(actions[step["action"]]), name


def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for value in obj.values():
            yield from walk(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk(value)


for entry in walk(dashboard):
    if entry.get("perform_action") == "script.turn_on":
        target = entry["target"]["entity_id"]
        assert target.startswith("script.") and target[7:] in ha_scripts, target
    if isinstance(entry.get("entity"), str) and entry["entity"].startswith("script."):
        assert entry["entity"][7:] in ha_scripts, entry["entity"]

print(f"OK: YAML; {len(actions)} API actions, {len(ha_scripts)} HA scripts, dashboard references")

scripts = {s["id"]: s for s in esp["script"]}
queue = scripts["c14_queue"]["then"][0]["lambda"]
builder = scripts["c14_send_once"]["then"][1]["uart.write"]["data"]
decoder = esp["uart"][0]["debug"]["sequence"][0]["lambda"]
expiry = esp["interval"][0]["then"][0]["lambda"]

prefix = r'''
#include <vector>
#include <cstdint>
#include <cstdlib>
#include <string>
#include <iostream>
#include <sstream>
#include <cassert>
#include <cmath>
using namespace std;
int c14_address=41, c14_command=0x52, c14_value=0;
vector<int> c14_registers;
bool c14_pending=false;
uint32_t c14_requested_at=0, clock_ms=1234;
unsigned sent=0;
struct FakeScript {
    bool running=false;
    bool is_running() { return running; }
    void execute() { ++sent; }
} c14_send_once;
struct NumericSensor {
    float state=NAN;
    void publish_state(float v) { state=v; }
} r810_temperature, r810_target_temperature, r810_buffer_temperature,
  r810_outdoor_temperature, r810_pump_enabled, nano_airing_active, nano_airing_time;
struct TextSensor {
    string state;
    void publish_state(const char *v) { state=v; }
} nano_program;
namespace esphome { namespace uart { enum Direction { UART_DIRECTION_RX, UART_DIRECTION_TX }; } }
struct UARTDebug { static void log_hex(esphome::uart::Direction, const vector<uint8_t>&, char) {} };
uint32_t millis() { return clock_ms; }
#define id(x) x
#define ESP_LOGI(...) do{}while(0)
#define ESP_LOGD(...) do{}while(0)
#define ESP_LOGW(...) do{}while(0)
'''
cpp = prefix
for enabled in (False, True):
    label = str(enabled).lower()
    cpp += f"void queue_{label}(int address, int command, vector<int> registers, int value) {{\n"
    cpp += queue.replace("${enable_writes}", label) + "\n}\n"
cpp += "vector<uint8_t> build_frame() {\n" + builder + "\n}\n"
cpp += "void decode(esphome::uart::Direction direction, vector<uint8_t> bytes) {\n" + decoder + "\n}\n"
cpp += "void expire() {\n" + expiry + "\n}\n"
cpp += r'''
vector<uint8_t> hex(const string &s) {
    istringstream stream(s);
    vector<uint8_t> result;
    string tok;
    while(stream>>tok) result.push_back(stoul(tok,nullptr,16));
    return result;
}
void assert_frame(const vector<uint8_t>& f) {
    assert(f.size()==30 && f[29]==0x23);
    unsigned sum=0;
    for(size_t i=0;i<f.size();++i) if(i!=2) sum+=f[i];
    assert(f[2]==(sum&127));
}
void reset() { c14_pending=false; c14_send_once.running=false; }
int main() {
    queue_false(41,0x57,{108},4); assert(!c14_pending);
    queue_true(41,0x57,{81},1); assert(!c14_pending);
    queue_true(99,0x57,{61},1); assert(!c14_pending);
    queue_true(41,0x57,{108},7); assert(!c14_pending);
    queue_true(11,0x57,{61},2); assert(!c14_pending);
    queue_true(41,0x57,{108,61},1); assert(!c14_pending);
    queue_true(41,0x52,{0},0); assert(!c14_pending);
    queue_true(41,0x52,{16384},0); assert(!c14_pending);
    queue_true(41,0x52,{},0); assert(!c14_pending);
    queue_true(41,0x52,{1,2,3,4,5,6,7},0); assert(!c14_pending);
    queue_true(41,0x53,{108},0); assert(!c14_pending);
    queue_false(41,0x52,{108},0); assert(c14_pending);
    auto f = build_frame();
    assert_frame(f);
    assert(f == hex("A9 52 34 70 00 00 6C 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23"));
    queue_true(11,0x57,{61},1); assert(build_frame()==f); // busy
    reset(); c14_send_once.running=true;
    queue_true(11,0x57,{61},1); assert(!c14_pending);
    reset();
    queue_true(41,0x57,{108},4); assert(c14_pending);
    assert(build_frame()==hex("A9 57 3D 70 00 00 6C 0F 54 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23"));
    for(int p=0;p<7;++p) {
        reset();
        queue_true(41,0x57,{108},p); assert(c14_pending);
        f=build_frame(); assert_frame(f);
        assert(f[0]==0xA9 && f[6]==108 && f[8]==0x50+p);
    }
    for(int p=0;p<2;++p) {
        reset();
        queue_true(11,0x57,{61},p); assert(c14_pending);
        f=build_frame(); assert_frame(f);
        assert(f[0]==0x8B && f[6]==61 && f[8]==0x50+p);
    }
    reset(); queue_false(99,0x54,{1,127,128,255,256,16383},0);
    f=build_frame(); assert_frame(f); assert(f[0]==0xE3 && f[1]==0x54);
    assert(f[13]==1 && f[14]==0 && f[25]==127 && f[26]==127);
    reset(); queue_true(41,0x57,{108},4);
    auto window = hex("F0 44 00 29 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 23");
    assert_frame(window);
    auto damaged=window; damaged[8]=1;
    decode(esphome::uart::UART_DIRECTION_RX,damaged); assert(c14_pending && sent==0);
    decode(esphome::uart::UART_DIRECTION_RX,{1,2}); assert(c14_pending && sent==0);
    decode(esphome::uart::UART_DIRECTION_TX,window); assert(c14_pending && sent==0);
    decode(esphome::uart::UART_DIRECTION_RX,window); assert(!c14_pending && sent==1);
    decode(esphome::uart::UART_DIRECTION_RX,window); assert(sent==1);
    queue_true(41,0x57,{108},4); assert(c14_pending);
    clock_ms+=10001; expire(); assert(!c14_pending);
    decode(esphome::uart::UART_DIRECTION_RX,window); assert(sent==1);
    auto r810=hex("E4 21 02 0B 0E 40 00 02 14 15 10 42 2B 7E 41 2B 2B 22 32 7E 00 01 00 00 2B 00 00 21 25 23");
    assert_frame(r810);
    decode(esphome::uart::UART_DIRECTION_RX,r810);
    assert(r810_temperature.state==23 && r810_target_temperature.state==23);
    assert(r810_buffer_temperature.state==45 && r810_pump_enabled.state==1);
    assert(fabs(r810_outdoor_temperature.state-11.4)<0.001);
    auto nano=hex("E4 21 66 29 0A 50 00 02 14 15 7E 00 11 4F 11 31 7E 7E 7E 7E 7E 7E 7E 28 32 01 1A 04 05 23");
    assert_frame(nano);
    decode(esphome::uart::UART_DIRECTION_RX,nano);
    assert(nano_program.state=="Wedlug zegara");
    auto aero=hex("E4 21 35 63 09 7D 00 54 12 00 7E 34 11 3E 0B 7F 38 40 10 75 7F 00 3C 00 00 3C 3C 03 00 23");
    assert_frame(aero);
    decode(esphome::uart::UART_DIRECTION_RX,aero);
    assert(nano_airing_active.state==0);
    auto settings=hex("E3 44 07 29 3B 00 64 64 0F 00 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 7E 1E 00 00 00 7E 7E 7E 00 23");
    assert_frame(settings);
    decode(esphome::uart::UART_DIRECTION_RX,settings);
    assert(nano_airing_time.state==15);
}
'''
with tempfile.TemporaryDirectory() as d:
    src = pathlib.Path(d) / "test.cpp"
    binary = pathlib.Path(d) / "test"
    src.write_text(cpp, encoding="utf-8")
    subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", str(src), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print("OK: actual C++ queue, frame builder, decoder, timeout, golden captures and write protection")
print("Note: ESPHome firmware compilation and hardware validation are not covered by this test.")
