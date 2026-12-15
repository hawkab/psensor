# Psensor

Psensor is a graphical hardware monitoring application for Linux.

This branch adds a compact **heat and load explanation** opened from the tray,
recent process history, optional detailed graphs, a process inspector,
per-sensor sustained-threshold commands, and native desktop notifications that
open the relevant sensor through a `psensor://` link. The new interface is in Russian.

Process links and table rows have a **Terminate process** context action with
explicit confirmation. It sends SIGTERM to one verified PID/start-time identity;
other users' processes use a standard polkit authorization prompt.

It also fixes tray icons and keeps GTK responsive when sensor providers are busy.
The history collector reads AMD Tctl or the hottest Intel package. It checks CPU
activity every two seconds and scans processes every six seconds when cool and
idle with the analysis window closed. Graphs and the inspector load on demand.
Optional temperature colors turn the tray icon orange at 90–95 °C and blink red
above 95 °C; both thresholds are configurable independently of cooling timers.

**Build, install and use this branch:** [Russian guide](doc/analysis/README.ru.md).
See [performance and architecture](doc/analysis/PERFORMANCE.md) and
[fan monitoring on IT8689 and IT8613E](doc/analysis/FANS.md).

The branch starts from `chinf/psensor`'s `master` (`4270c90`), fast-forwarded
through the official GitLab history to `7e4173d` before the feature changes.
[PR #35](https://github.com/chinf/psensor/pull/35) was reviewed; its graph-group
and Psensor2 feature branch is not included. The manpage build dependency was
adapted from its approach. The attribution, command rules, notifications,
lazy UI and performance fixes are implemented here.

It draws realtime charts and raises alerts about:

 * the temperature of the motherboard and CPU sensors (using
   lm-sensors).
 * the temperature of the NVidia GPUs (using XNVCtrl).
 * the temperature of ATI GPUs (using ATI ADL SDK).
 * the temperature of the Hard Disk Drives (using hddtemp, libatasmart
   or udisks2).
 * the rotation speed of the fans.
 * the temperature of a remote computer.
 * the CPU load.

Alerts are using Desktop Notification and a specific GTK+ status icon.

For Ubuntu users, Psensor is providing an Application Indicator which turns
red under alert and a menu for quickly check all sensors.

It is possible to monitor remotely a computer:

 * start `psensor-server` on the remote computer.

 * start `psensor` using: `psensor --url=http://hostname:3131`.

`psensor-server` is a minimal Web server, a Web browser can be used to
monitor the remote computer by opening the URL:
`http://hostname:3131`.

**WARNING**
`psensor-server` does not provide any way to restrict the connection
to the HTTP server, worst, no effort has been made against malicious
HTTP attacks.  You should make the +psensor-server+ port available
only to a network or computer you trust by using the usual network
security tools of the system (for example:
http://www.netfilter.org/projects/iptables/index.html).

## Installation Using Distribution Packages

### Debian

For Debian, the binary and source packages are available in the
Wheezy, unstable and testing repositories.

Debian package information is available at:
http://packages.qa.debian.org/p/psensor.html.

To do the installation:
```
sudo apt-get install psensor psensor-server
```

### Ubuntu

Since Ubuntu Oneiric (11.10), psensor is available in the universe
repository of Ubuntu.

To install +psensor+ or +psensor-server+:
```
sudo apt-get install psensor
sudo apt-get install psensor-server
```

Or search them in the Ubuntu Software Center.

## Installation From Source Archive

`psensor` and `psensor-server` can be compiled and installed on any
modern GNU/Linux distribution.

### Compilation Prerequisites

The compilation of `psensor` requires:

 * make
 * gcc (or llvm)
 * lm-sensors
 * library sensors4
 * library gtk3 >=3.22 and GLib/GIO >=2.66
 * help2man (optional, required to produce the manpage)
 * asciidoctor (optional, required to produce the html version of the
   faq)
 * cppcheck (optional, static source checker)
 * library libnotify (optional)
 * library Ayatana AppIndicator 3 (required for the analysis tray entry)
 * library libXNVCtrl (optional)
 * library json-c >= 0.11.99 and curl (optional, required for remote monitoring)
 * library unity (>=v3.4.2, optional)
 * library gtop2 (optional, required for CPU usage)
 * library atasmart (optional, for disk monitoring)
 * library udisk2 (optional, for disk monitoring)

The specific requirements for +psensor-server+:

 * library libmicrohttpd
 * library json-c >= 0.11.99

### Compilation and Installation Steps

1. download the source archive from: http://wpitchoune.net/psensor/files
2. Extract files from the source archive
3. Compilation: ``./configure;make clean all`
4. Installation:  +make install+ (require to have root permission)
5. Start the sensor detection script: +sensors-detect+ and follows the
instructions. Reboot or activate the kernel modules which have
been found.
6. Run: `psensor`

### ATI/AMD GPU Support

When the OpenSource ATI driver is used, the monitoring
information is available throw lm-sensors and does not require the
following instructions.

When the proprietary ATI driver(Catalyst) is used, the build is
requiring an additional library.

Download the
http://developer.amd.com/sdks/ADLSDK/Pages/default.aspx[ATI ADL SDK]
and extracts the files of the archive into a directory [dir].

Replace the step 3. of the above section by +./configure
--with-libatiadl=[dir]+ where +[dir]+ must be the directory where you
have extracted the ATI ADL SDK. Other steps are indentical.

## Contact

Bugs and comments can be sent to jeanfi@gmail.com.

Home page: http://wpitchoune.net/psensor
