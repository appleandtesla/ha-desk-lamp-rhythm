"""Offline checks. Run with Python, PyYAML, and Jinja2 installed."""
from pathlib import Path
from types import SimpleNamespace
from math import sin, pi
import yaml
from jinja2 import Environment, StrictUndefined

class BlueprintLoader(yaml.SafeLoader):
    pass

BlueprintLoader.add_constructor('!input', lambda loader, node: {'input': loader.construct_scalar(node)})
path = Path(__file__).parent / 'blueprints/automation/desk_lamp_rhythm.yaml'
blueprint = yaml.load(path.read_text(), Loader=BlueprintLoader)
inputs = blueprint['blueprint']['input']
env = Environment(undefined=StrictUndefined)

def inspect(value):
    if isinstance(value, dict):
        if set(value) == {'input'}:
            assert value['input'] in inputs, value
        for child in value.values():
            inspect(child)
    elif isinstance(value, list):
        for child in value:
            inspect(child)
    elif isinstance(value, str) and ('{{' in value or '{%' in value):
        env.parse(value)

inspect(blueprint)
variables = blueprint['actions'][2]['variables']
target = env.from_string(variables['target_pct'])
count = 0
for elevation_peak in (None, 30, 60):
    previous = None
    for minute in range(1440):
        elevation = None if elevation_peak is None else elevation_peak * sin((minute - 360) * pi / 720)
        levels = [int(target.render(band=band, now=lambda: SimpleNamespace(hour=minute // 60, minute=minute % 60), state_attr=lambda *_: elevation)) for band in ('dark', 'dim', 'bright')]
        assert all(low <= actual <= high for low, actual, high in zip((30, 20, 8), levels, (80, 55, 15)))
        assert levels[0] > levels[1] > levels[2]
        if previous:
            assert max(abs(a - b) for a, b in zip(levels, previous)) <= 1
        previous = levels
        count += 3
band = env.from_string(variables['band'])
for event, age, expected in [('dim', 1, 'dark'), ('dim', 4, 'dim'), ('dark', 10, 'dark'), ('bright', 1, 'bright')]:
    assert band.render(event_band=event, motion_dark='binary_sensor.example', now=lambda: 100, as_timestamp=lambda v, *args: v, states={'binary_sensor.example': SimpleNamespace(last_changed=100-age)}).strip() == expected
ramp = blueprint['actions'][-1]['repeat']
assert ramp['count'] == 5
assert len([x for x in ramp['sequence'] if 'condition' in x]) == 5
assert ramp['sequence'][-2]['data'].keys() == {'brightness_pct'}
assert blueprint['actions'][0]['then'][0]['data']['duration'] == '00:30:00'
assert len(blueprint['triggers']) == 4
assert blueprint['mode'] == 'restart'
assert 'color_temp' not in path.read_text()
print(f'PASS: {count} target evaluations, band precedence, input references, Jinja syntax, and ramp structure')
