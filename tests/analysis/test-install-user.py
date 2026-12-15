# SPDX-License-Identifier: GPL-2.0-or-later
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix='psensor-install-test-') as directory:
    root = Path(directory)
    prefix = root / 'runtime with spaces %'
    for name in ('bin/psensor', 'share/psensor-analysis/heat-monitor.py',
                 'share/psensor-analysis/load-window.py', 'share/psensor-analysis/icons/psensor_normal.png'):
        path = prefix / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('test fixture')
    schema = prefix/'share/glib-2.0/schemas/psensor.gschema.xml'
    schema.parent.mkdir(parents=True)
    schema.write_bytes((ROOT/'src/psensor.gschema.xml').read_bytes())
    env = {**os.environ, 'XDG_CONFIG_HOME':str(root/'config'), 'XDG_DATA_HOME':str(root/'data')}
    command = ['/usr/bin/python3', str(ROOT/'scripts/install-user.py'), '--runtime-prefix', str(prefix), '--no-register']
    subprocess.run(command, env=env, check=True, stdout=subprocess.DEVNULL)
    unit = root/'config/systemd/user/psensor-analysis.service'
    desktop = root/'data/applications/psensor.desktop'
    assert 'runtime with spaces %%' in unit.read_text()
    assert '--adaptive' in unit.read_text()
    assert 'PartOf=graphical-session.target' in unit.read_text()
    assert 'WantedBy=graphical-session.target' in unit.read_text()
    assert 'Hidden=true' in (root/'config/autostart/psensor.desktop').read_text()
    schemas = root/'data/glib-2.0/schemas'
    assert (schemas/schema.name).resolve() == schema
    subprocess.run(['glib-compile-schemas', '--strict', '--dry-run', schemas], check=True)
    keys = subprocess.check_output(['gsettings', 'list-keys', 'psensor'], text=True,
        env={**env, 'GSETTINGS_BACKEND':'memory', 'XDG_DATA_DIRS':str(root/'data'), 'GSETTINGS_SCHEMA_DIR':str(schemas)})
    assert 'interface-hide-on-startup' in keys.splitlines()
    assert '%U' in desktop.read_text() and 'MimeType=x-scheme-handler/psensor;' in desktop.read_text()
    assert 'GDK_BACKEND=x11' in desktop.read_text()
    subprocess.run(['desktop-file-validate', str(desktop)], check=True)
    unit.write_text('previous user configuration')
    subprocess.run(command, env=env, check=True, stdout=subprocess.DEVNULL)
    backups = list(unit.parent.glob(unit.name+'.previous-*'))
    assert len(backups) == 1 and backups[0].read_text() == 'previous user configuration'
    subprocess.run(command, env=env, check=True, stdout=subprocess.DEVNULL)
    assert len(list(unit.parent.glob(unit.name+'.previous-*'))) == 1
    assert not list(schemas.glob('*.previous-*'))
print('PASS: per-user installation, spaced paths, URI registration, idempotence, previous configuration backup')
