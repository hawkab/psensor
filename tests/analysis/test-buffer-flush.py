from pathlib import Path
import importlib.util
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT / 'analysis'))
import os,signal,sqlite3,subprocess,time
from pathlib import Path
import tempfile
fixture=tempfile.TemporaryDirectory(prefix='psensor-flush-test-');state=Path(fixture.name)
process=subprocess.Popen(['/usr/bin/python3',str(ROOT/'analysis/heat-monitor.py'),'--samples','8'],env={**os.environ,'XDG_STATE_HOME':str(state)})
dbfile=state/'psensor-analysis/history.sqlite3'
try:
    deadline=time.monotonic()+3
    while not dbfile.exists() and time.monotonic()<deadline: time.sleep(.05)
    time.sleep(4.5)
    db=sqlite3.connect(dbfile)
    assert db.execute('SELECT COUNT(*) FROM samples_v2').fetchone()[0]==0
    process.send_signal(signal.SIGUSR1)
    deadline=time.monotonic()+1
    while time.monotonic()<deadline:
        n=db.execute('SELECT COUNT(*) FROM samples_v2').fetchone()[0]
        if n>=2: break
        time.sleep(.02)
    assert n>=2
    timestamps=[r[0] for r in db.execute('SELECT ts FROM samples_v2 ORDER BY ts')]
    assert all(1.8 < b-a < 2.3 for a,b in zip(timestamps,timestamps[1:]))
    print('PASS: closed-view writes are batched; on-demand flush publishes fresh samples without extra sampling')
    db.close()
finally:
    process.terminate();process.wait(timeout=3)
assert process.returncode==0
print('PASS: graceful shutdown flushes pending telemetry')

fixture.cleanup()

# Simulate a cool, idle machine, followed by a burst of CPU work. A skipped
# scan must preserve the full elapsed time and tick counts in the next sample.
spec = importlib.util.spec_from_file_location('monitor', ROOT/'analysis/heat-monitor.py')
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)
with patch.object(monitor, 'time') as clock, patch.object(monitor, 'threading') as threads, \
     patch.object(monitor, 'signal'), patch.object(monitor, 'HistoryWriter') as writer, \
     patch.object(monitor, 'Hardware') as hw, patch.object(monitor, 'processes', return_value={}) as scans, \
     patch.object(monitor, 'machine_cpu') as cpu:
    clock.monotonic.return_value = 0
    def advance(seconds):
        clock.monotonic.return_value += seconds
    threads.Event.return_value.wait.side_effect = advance
    writer.return_value.lease_until = 0
    hw.return_value.sample.return_value = {'temps': {'Package id 0': 40}}
    cpu.side_effect = [(0, 0, 0), (100, 99, 0), (200, 198, 0), (300, 297, 0),
                       (400, 396, 0), (500, 410, 0)]
    monitor.run(count=3, adaptive=True)
    samples = [call.args for call in writer.return_value.add.call_args_list]
    assert [sample[1] for sample in samples] == [2, 6, 2]
    assert samples[1][2]['counts'] == [300, 297, 0]
    assert cpu.call_count == 6 and scans.call_count == 4
print('PASS: idle process scans coalesce, CPU counters stay complete, load restores fast sampling')
