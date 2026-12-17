[![Python 3.5](https://img.shields.io/badge/Python-3.5-yellow.svg)](http://www.python.org/download/)
[![python](https://img.shields.io/badge/python-2.7-brightgreen.svg)](https://www.python.org/downloads/release/python-2714/)
[![OS](https://img.shields.io/badge/Tested%20On-Linux%20%7C%20Android-yellowgreen.svg)](https://termux.com/)






# Wifi-Hacking.py  ![alt tag](http://icons.iconarchive.com/icons/icons8/ios7/48/Network-Wifi-Logo-icon.png)



No Need To Ask Wifi Password, HACK it..! This Cyber Security Tool, Will Hack For You Any Wifi-Password..!


[![asciicast](https://asciinema.org/a/362908.svg)](https://asciinema.org/a/362908)


## Feutures and Contains :


```bash 
1)  Start monitor mode

2)  Stop monitor mode

3)  Scan Networks

4)  Getting Handshake (monitor mode needed)

5)  Install Wireless tools

6)  Crack Handshake with rockyou.txt (handshake needed)

7)  Crack Handshake with wordlist (handshake needed)

8)  Crack Handshake without wordlist (handshake, essid needed)

9)  Create wordlist

10) WPS Networks attacks (bssid, monitor mode needed)

11) Scan for WPS Networks

12) Verify handshake capture (checks a .cap for a valid handshake)

13) Crack Handshake with hashcat / GPU (fast; handshake needed)

14) Deauth attack (monitor mode, bssid needed)

15) PMKID attack / capture (clientless; crack with menu 13)

16) Scan networks and save to CSV (monitor mode needed)

17) Show scan results (parse an airodump CSV, sorted by signal)

18) Generate session report (summarise results.log)

19) WPS PIN dictionary attack (reaver, PIN list needed)

20) Guided attack (scan -> pick -> capture -> verify -> crack)

21) Change MAC address (macchanger: random / set / restore)

0)  About

00) Exit
```

> Crack attempts and results are appended to `results.log`.

## Tested On :

* Kali Linux
* BlackArch Linux
* Ubuntu
* Kali Nethunter
* Termux ( Rooted Devices)
* Parrot OS


# Installation


### Kali Linux / Ubuntu / Parrot OS

```bash
1) sudo apt-get update && apt-get install git
2) sudo git clone https://github.com/ankit0183/Wifi-Hacking
3) cd Wifi-Hacking/
4) sudo python3 Wifi-Hacking.py
```

## Usage

The toolkit is organised as the `wifi_hacking` Python package. You can launch
it either way:

```bash
sudo python3 Wifi-Hacking.py        # backward-compatible launcher
sudo python3 -m wifi_hacking        # run the package directly
```

Command-line options:

```bash
--version          show the version and exit
--check            check that required tools are installed, then exit
-m, --menu ID      run a single menu item (e.g. -m 12) then exit
--log PATH         write the results log to PATH (default: results.log)
--no-root-check    skip the root-privilege warning at startup
```

### Project layout

```
Wifi-Hacking.py          backward-compatible launcher (shim)
wifi_hacking/
    __init__.py          package metadata / version
    config.py            colors, tool lists, paths, charset tables
    ui.py                input/output helpers, dependency & log helpers
    actions.py           one function per menu action
    menu.py              menu dispatch table, banner, interactive loop
    report.py            pure CSV/log parsing and report formatting
    cli.py               argparse entry point
    __main__.py          enables `python -m wifi_hacking`
tests/
    test_wifi_hacking.py unit tests (stdlib unittest, no dependencies)
```

### Tests

```bash
python3 -m unittest discover -s tests -v
```

## Creator

(Ankit Kanojiya) Hey, Dont Forget To say Thanks me :smile:


# SCREENSHOT


![](Snapshots/0.png)
![](Snapshots/1.png)
![](Snapshots/2.png)
![](Snapshots/3.png)
![](Snapshots/4.png)
![](Snapshots/5.png)
![](Snapshots/6.png)
![](Snapshots/7.png)





# Feel Free To Contact Me.


 ### if you like my work, Buy me a Cup of Coffee PhonePay/PayTm/GPAy 9768367597

### Whats App Me: +919768367597  

### - [Instagram](https://www.instagram.com/ankit_kanojiya69/)


# Disclaimer 


Wifi-Hacking tool not responsible for misuse and for illegal purposes. Use it only for Pentest or Educational purpose :smile: !!!



> Pull requests are always welcome.. :)  





###### Donation

If this CyberSecurity tool has been useful for you, feel free to thank me by buying me a coffee. :)
 
 
 
 
### Happy Hacking ( Privacy & Security No Such Things Exists in digital World, We Can Hack Everything )





