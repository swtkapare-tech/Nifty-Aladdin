#!/usr/bin/env python3
"""
NIFTY ALADDIN - live scalping terminal (single file)
====================================================
Screen and engine in one file. Nothing to install - Python 3.6+ standard library only.

RUN ON YOUR OWN COMPUTER
    python3 nifty_aladdin.py
    open http://localhost:8777

RUN ON A HOST SO YOUR PHONE CAN USE IT
    Any Python host works (Render, Railway, Fly, a VPS). Set nothing except PORT,
    which most hosts set for you. The app reads $PORT and binds 0.0.0.0.

WHY IT NEEDS A SERVER AT ALL
    NSE answers with "Access-Control-Allow-Origin: beta.nseindia.com", so a web page
    on any other domain is blocked by the browser. Something has to fetch NSE
    server-side. That is this file.
"""

import json
import math
import os
import sqlite3
import sys
import threading
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
import base64 as _b64
_HTML_B64 = (
    "PCFET0NUWVBFIGh0bWw+CjxodG1sIGxhbmc9ImVuIj4KPGhlYWQ+CjxtZXRhIGNoYXJzZXQ9IlVURi04Ij4KPG1ldGEgbmFtZT0i"
    "dmlld3BvcnQiIGNvbnRlbnQ9IndpZHRoPWRldmljZS13aWR0aCwgaW5pdGlhbC1zY2FsZT0xLjAiPgo8dGl0bGU+TklGVFkgQWxh"
    "ZGRpbiDigJQgTGl2ZTwvdGl0bGU+CjxsaW5rIHJlbD0icHJlY29ubmVjdCIgaHJlZj0iaHR0cHM6Ly9mb250cy5nb29nbGVhcGlz"
    "LmNvbSI+CjxsaW5rIHJlbD0icHJlY29ubmVjdCIgaHJlZj0iaHR0cHM6Ly9mb250cy5nc3RhdGljLmNvbSIgY3Jvc3NvcmlnaW4+"
    "CjxsaW5rIGhyZWY9Imh0dHBzOi8vZm9udHMuZ29vZ2xlYXBpcy5jb20vY3NzMj9mYW1pbHk9SW5zdHJ1bWVudCtTZXJpZjppdGFs"
    "QDA7MSZmYW1pbHk9SUJNK1BsZXgrU2Fuczp3Z2h0QDQwMDs1MDA7NjAwJmZhbWlseT1JQk0rUGxleCtNb25vOndnaHRANDAwOzUw"
    "MDs2MDAmZGlzcGxheT1zd2FwIiByZWw9InN0eWxlc2hlZXQiPgo8c3R5bGU+CiAgOnJvb3R7CiAgICAtLWJnOiNmYWY4ZjU7IC0t"
    "c3VyZmFjZTojZmZmOyAtLXN1cmZhY2UtMjojZjRmMWVjOyAtLWJvcmRlcjojZTJkZGQ0OwogICAgLS1pbms6IzFjMWExNzsgLS1p"
    "bmstZGltOiM2YjY0NTk7IC0taW5rLWZhaW50OiM5YTkyODU7CiAgICAtLXVwOiMxZDZmNDI7IC0tZG93bjojYTgzMzFmOyAtLWFj"
    "Y2VudDojYzI0MTBjOyAtLWFjY2VudC1zb2Z0OiNmNmU3ZGU7CiAgICAtLW1vbm86J0lCTSBQbGV4IE1vbm8nLHVpLW1vbm9zcGFj"
    "ZSxtb25vc3BhY2U7CiAgICAtLXNhbnM6J0lCTSBQbGV4IFNhbnMnLC1hcHBsZS1zeXN0ZW0sc2Fucy1zZXJpZjsKICAgIC0tc2Vy"
    "aWY6J0luc3RydW1lbnQgU2VyaWYnLEdlb3JnaWEsc2VyaWY7CiAgfQogICp7Ym94LXNpemluZzpib3JkZXItYm94O21hcmdpbjow"
    "O3BhZGRpbmc6MH0KICBib2R5e2JhY2tncm91bmQ6dmFyKC0tYmcpO2NvbG9yOnZhcigtLWluayk7Zm9udC1mYW1pbHk6dmFyKC0t"
    "c2Fucyk7Zm9udC1zaXplOjE1cHg7CiAgICBsaW5lLWhlaWdodDoxLjU7cGFkZGluZzowIDE0cHggNjBweDstd2Via2l0LXRleHQt"
    "c2l6ZS1hZGp1c3Q6MTAwJX0KICAud3JhcHttYXgtd2lkdGg6NjgwcHg7bWFyZ2luOjAgYXV0b30KCiAgLyogc3RpY2t5IGNvbnRy"
    "b2wgYmFyICovCiAgLmJhcntwb3NpdGlvbjpzdGlja3k7dG9wOjA7ei1pbmRleDoyMDtiYWNrZ3JvdW5kOnJnYmEoMjUwLDI0OCwy"
    "NDUsLjk0KTsKICAgIGJhY2tkcm9wLWZpbHRlcjpibHVyKDEwcHgpO2JvcmRlci1ib3R0b206MXB4IHNvbGlkIHZhcigtLWJvcmRl"
    "cik7CiAgICBtYXJnaW46MCAtMTRweCAxNnB4O3BhZGRpbmc6MTFweCAxNHB4fQogIC5iYXItaW57bWF4LXdpZHRoOjY4MHB4O21h"
    "cmdpbjowIGF1dG87ZGlzcGxheTpmbGV4O2FsaWduLWl0ZW1zOmNlbnRlcjtnYXA6MTJweH0KICAuYnJhbmR7Zm9udC1mYW1pbHk6"
    "dmFyKC0tc2VyaWYpO2ZvbnQtc2l6ZToxOXB4O2xpbmUtaGVpZ2h0OjEuMTt3aGl0ZS1zcGFjZTpub3dyYXB9CiAgLmJyYW5kIHNt"
    "YWxse2Rpc3BsYXk6YmxvY2s7Zm9udC1mYW1pbHk6dmFyKC0tbW9ubyk7Zm9udC1zaXplOjlweDtsZXR0ZXItc3BhY2luZzouMTJl"
    "bTsKICAgIHRleHQtdHJhbnNmb3JtOnVwcGVyY2FzZTtjb2xvcjp2YXIoLS1pbmstZmFpbnQpO21hcmdpbi10b3A6MnB4fQogIC5z"
    "cGFjZXJ7ZmxleDoxfQogIC5zdGF0dXN7Zm9udC1mYW1pbHk6dmFyKC0tbW9ubyk7Zm9udC1zaXplOjkuNXB4O3RleHQtYWxpZ246"
    "cmlnaHQ7bGluZS1oZWlnaHQ6MS41OwogICAgY29sb3I6dmFyKC0taW5rLWRpbSk7d2hpdGUtc3BhY2U6bm93cmFwfQogIC5kb3R7"
    "ZGlzcGxheTppbmxpbmUtYmxvY2s7d2lkdGg6NnB4O2hlaWdodDo2cHg7Ym9yZGVyLXJhZGl1czo1MCU7YmFja2dyb3VuZDp2YXIo"
    "LS11cCk7CiAgICBtYXJnaW4tcmlnaHQ6NHB4O3ZlcnRpY2FsLWFsaWduOm1pZGRsZX0KICAuZG90Lndhcm57YmFja2dyb3VuZDoj"
    "Yzk4MjBhfQogIC5kb3QuYmFke2JhY2tncm91bmQ6dmFyKC0tZG93bil9CiAgYnV0dG9ue2ZvbnQtZmFtaWx5OnZhcigtLW1vbm8p"
    "O2ZvbnQtc2l6ZToxMXB4O2xldHRlci1zcGFjaW5nOi4wOGVtO3RleHQtdHJhbnNmb3JtOnVwcGVyY2FzZTsKICAgIGZvbnQtd2Vp"
    "Z2h0OjYwMDtib3JkZXI6MXB4IHNvbGlkIHZhcigtLWluayk7YmFja2dyb3VuZDp2YXIoLS1pbmspO2NvbG9yOiNmZmY7CiAgICBw"
    "YWRkaW5nOjlweCAxNHB4O2JvcmRlci1yYWRpdXM6OHB4O2N1cnNvcjpwb2ludGVyO3RyYW5zaXRpb246LjE1czt3aGl0ZS1zcGFj"
    "ZTpub3dyYXB9CiAgYnV0dG9uOmhvdmVye2JhY2tncm91bmQ6IzAwMH0KICBidXR0b246ZGlzYWJsZWR7b3BhY2l0eTouNDU7Y3Vy"
    "c29yOmRlZmF1bHR9CiAgYnV0dG9uLmdob3N0e2JhY2tncm91bmQ6dHJhbnNwYXJlbnQ7Y29sb3I6dmFyKC0taW5rLWRpbSk7Ym9y"
    "ZGVyLWNvbG9yOnZhcigtLWJvcmRlcil9CiAgYnV0dG9uLmdob3N0OmhvdmVye2JhY2tncm91bmQ6dmFyKC0tc3VyZmFjZS0yKTtj"
    "b2xvcjp2YXIoLS1pbmspfQogIGJ1dHRvbi5naG9zdC5vbntiYWNrZ3JvdW5kOnZhcigtLWFjY2VudC1zb2Z0KTtib3JkZXItY29s"
    "b3I6dmFyKC0tYWNjZW50KTtjb2xvcjp2YXIoLS1hY2NlbnQpfQoKICAuaGVyb3tiYWNrZ3JvdW5kOnZhcigtLXN1cmZhY2UpO2Jv"
    "cmRlcjoxcHggc29saWQgdmFyKC0tYm9yZGVyKTtib3JkZXItcmFkaXVzOjE0cHg7CiAgICBwYWRkaW5nOjIwcHg7bWFyZ2luLWJv"
    "dHRvbToxM3B4O2JveC1zaGFkb3c6MCAxcHggMnB4IHJnYmEoMjgsMjYsMjMsLjA0KX0KICAubGJse2ZvbnQtZmFtaWx5OnZhcigt"
    "LW1vbm8pO2ZvbnQtc2l6ZToxMHB4O2xldHRlci1zcGFjaW5nOi4xM2VtO3RleHQtdHJhbnNmb3JtOnVwcGVyY2FzZTsKICAgIGNv"
    "bG9yOnZhcigtLWluay1mYWludCk7bWFyZ2luLWJvdHRvbTo3cHh9CiAgLnByaWNle2ZvbnQtZmFtaWx5OnZhcigtLW1vbm8pO2Zv"
    "bnQtc2l6ZTpjbGFtcCgzNnB4LDExdncsNTBweCk7Zm9udC13ZWlnaHQ6NjAwOwogICAgbGV0dGVyLXNwYWNpbmc6LS4wM2VtO2xp"
    "bmUtaGVpZ2h0OjE7Zm9udC12YXJpYW50LW51bWVyaWM6dGFidWxhci1udW1zfQogIC5kZWx0YXtmb250LWZhbWlseTp2YXIoLS1t"
    "b25vKTtmb250LXNpemU6MTVweDtmb250LXdlaWdodDo2MDA7bWFyZ2luLXRvcDo3cHh9CiAgLnVwe2NvbG9yOnZhcigtLXVwKX0g"
    "LmRvd257Y29sb3I6dmFyKC0tZG93bil9IC5mbGF0e2NvbG9yOnZhcigtLWluay1kaW0pfQogIC5zdWJ7bWFyZ2luLXRvcDoxMnB4"
    "O3BhZGRpbmctdG9wOjEycHg7Ym9yZGVyLXRvcDoxcHggc29saWQgdmFyKC0tYm9yZGVyKTsKICAgIGZvbnQtc2l6ZToxNHB4O2Nv"
    "bG9yOnZhcigtLWluay1kaW0pfQoKICAuY2FyZHtiYWNrZ3JvdW5kOnZhcigtLXN1cmZhY2UpO2JvcmRlcjoxcHggc29saWQgdmFy"
    "KC0tYm9yZGVyKTtib3JkZXItcmFkaXVzOjE0cHg7CiAgICBwYWRkaW5nOjE3cHggMThweDttYXJnaW4tYm90dG9tOjEzcHh9CiAg"
    "LnNlY3tmb250LWZhbWlseTp2YXIoLS1tb25vKTtmb250LXNpemU6MTBweDtsZXR0ZXItc3BhY2luZzouMTNlbTt0ZXh0LXRyYW5z"
    "Zm9ybTp1cHBlcmNhc2U7CiAgICBjb2xvcjp2YXIoLS1hY2NlbnQpO2ZvbnQtd2VpZ2h0OjYwMDttYXJnaW4tYm90dG9tOjEzcHg7"
    "ZGlzcGxheTpmbGV4O2FsaWduLWl0ZW1zOmNlbnRlcjtnYXA6N3B4fQogIC5zZWM6OmJlZm9yZXtjb250ZW50OicnO3dpZHRoOjEy"
    "cHg7aGVpZ2h0OjJweDtiYWNrZ3JvdW5kOnZhcigtLWFjY2VudCl9CgogIC8qIGJpYXMgKi8KICAuYmlhc3tkaXNwbGF5OmZsZXg7"
    "YWxpZ24taXRlbXM6Y2VudGVyO2dhcDoxMXB4O21hcmdpbi1ib3R0b206MTNweH0KICAucGlsbHtmb250LWZhbWlseTp2YXIoLS1t"
    "b25vKTtmb250LXNpemU6MTJweDtmb250LXdlaWdodDo2MDA7bGV0dGVyLXNwYWNpbmc6LjA4ZW07CiAgICBwYWRkaW5nOjdweCAx"
    "M3B4O2JvcmRlci1yYWRpdXM6OTlweDtib3JkZXI6MXB4IHNvbGlkfQogIC5waWxsLnV7Y29sb3I6dmFyKC0tdXApO2JvcmRlci1j"
    "b2xvcjojYmNkOWM2O2JhY2tncm91bmQ6I2VlZjZmMH0KICAucGlsbC5ke2NvbG9yOnZhcigtLWRvd24pO2JvcmRlci1jb2xvcjoj"
    "ZThjOWI4O2JhY2tncm91bmQ6I2ZiZjBlZH0KICAucGlsbC5ue2NvbG9yOnZhcigtLWluay1kaW0pO2JvcmRlci1jb2xvcjp2YXIo"
    "LS1ib3JkZXIpO2JhY2tncm91bmQ6dmFyKC0tc3VyZmFjZS0yKX0KICAuYmlhcyAuc2N7Zm9udC1mYW1pbHk6dmFyKC0tbW9ubyk7"
    "Zm9udC1zaXplOjEwLjVweDtjb2xvcjp2YXIoLS1pbmstZmFpbnQpfQogIC53aHl7bGlzdC1zdHlsZTpub25lfQogIC53aHkgbGl7"
    "Zm9udC1zaXplOjEzLjVweDtjb2xvcjp2YXIoLS1pbmstZGltKTtwYWRkaW5nOjZweCAwIDZweCAxNXB4O3Bvc2l0aW9uOnJlbGF0"
    "aXZlO2xpbmUtaGVpZ2h0OjEuNH0KICAud2h5IGxpOjpiZWZvcmV7Y29udGVudDonJztwb3NpdGlvbjphYnNvbHV0ZTtsZWZ0OjJw"
    "eDt0b3A6MTNweDt3aWR0aDo1cHg7aGVpZ2h0OjVweDsKICAgIGJvcmRlci1yYWRpdXM6NTAlO2JhY2tncm91bmQ6dmFyKC0taW5r"
    "LWZhaW50KX0KICAucnVsZXttYXJnaW4tdG9wOjExcHg7cGFkZGluZy10b3A6MTFweDtib3JkZXItdG9wOjFweCBzb2xpZCB2YXIo"
    "LS1ib3JkZXIpOwogICAgZm9udC1mYW1pbHk6dmFyKC0tbW9ubyk7Zm9udC1zaXplOjEwcHg7Y29sb3I6dmFyKC0taW5rLWZhaW50"
    "KTtsaW5lLWhlaWdodDoxLjZ9CgogIC8qIHNwYXJrbGluZSAqLwogIC5zcGFya3t3aWR0aDoxMDAlO2hlaWdodDo5NnB4O2Rpc3Bs"
    "YXk6YmxvY2s7bWFyZ2luOjJweCAwIDEwcHh9CiAgLnN0YXRze2Rpc3BsYXk6Z3JpZDtncmlkLXRlbXBsYXRlLWNvbHVtbnM6cmVw"
    "ZWF0KDMsMWZyKTtnYXA6OHB4fQogIC5zdGF0e2JhY2tncm91bmQ6dmFyKC0tc3VyZmFjZS0yKTtib3JkZXItcmFkaXVzOjlweDtw"
    "YWRkaW5nOjlweCAxMHB4O3RleHQtYWxpZ246Y2VudGVyfQogIC5zdGF0IC5ue2ZvbnQtZmFtaWx5OnZhcigtLW1vbm8pO2ZvbnQt"
    "c2l6ZToxNXB4O2ZvbnQtd2VpZ2h0OjYwMDtmb250LXZhcmlhbnQtbnVtZXJpYzp0YWJ1bGFyLW51bXN9CiAgLnN0YXQgLmN7Zm9u"
    "dC1mYW1pbHk6dmFyKC0tbW9ubyk7Zm9udC1zaXplOjlweDtsZXR0ZXItc3BhY2luZzouMDdlbTt0ZXh0LXRyYW5zZm9ybTp1cHBl"
    "cmNhc2U7CiAgICBjb2xvcjp2YXIoLS1pbmstZmFpbnQpO21hcmdpbi10b3A6M3B4fQoKICAvKiBvaSBzdHJpcCAqLwogIC5vaXJv"
    "d3tkaXNwbGF5OmdyaWQ7Z3JpZC10ZW1wbGF0ZS1jb2x1bW5zOjU2cHggMWZyIDU2cHg7Z2FwOjlweDthbGlnbi1pdGVtczpjZW50"
    "ZXI7CiAgICBwYWRkaW5nOjdweCAwO2JvcmRlci1ib3R0b206MXB4IHNvbGlkIHZhcigtLWJvcmRlcik7Zm9udC1mYW1pbHk6dmFy"
    "KC0tbW9ubyk7Zm9udC1zaXplOjExLjVweH0KICAub2lyb3c6bGFzdC1jaGlsZHtib3JkZXItYm90dG9tOm5vbmV9CiAgLm9pcm93"
    "LmF0bXtiYWNrZ3JvdW5kOnZhcigtLWFjY2VudC1zb2Z0KTtib3JkZXItcmFkaXVzOjdweDtwYWRkaW5nOjdweCA2cHg7CiAgICBi"
    "b3JkZXItYm90dG9tOm5vbmU7bWFyZ2luOjJweCAwfQogIC5re3RleHQtYWxpZ246Y2VudGVyO2ZvbnQtd2VpZ2h0OjYwMDtmb250"
    "LXZhcmlhbnQtbnVtZXJpYzp0YWJ1bGFyLW51bXN9CiAgLmJhcnN7ZGlzcGxheTpmbGV4O2p1c3RpZnktY29udGVudDpjZW50ZXI7"
    "YWxpZ24taXRlbXM6Y2VudGVyO2dhcDo1cHg7aGVpZ2h0OjE4cHh9CiAgLmJ7aGVpZ2h0OjEzcHg7Ym9yZGVyLXJhZGl1czoycHg7"
    "bWluLXdpZHRoOjFweH0KICAuYi5we2JhY2tncm91bmQ6dmFyKC0tdXApfSAuYi5te2JhY2tncm91bmQ6dmFyKC0tZG93bil9CiAg"
    "LnZ7Zm9udC12YXJpYW50LW51bWVyaWM6dGFidWxhci1udW1zO3RleHQtYWxpZ246cmlnaHQ7Zm9udC1zaXplOjEwLjVweH0KICAu"
    "di5se3RleHQtYWxpZ246bGVmdDtjb2xvcjp2YXIoLS1pbmstZmFpbnQpfQoKICAvKiBsYWRkZXIgKi8KICAuc3RlcHtkaXNwbGF5"
    "OmZsZXg7Z2FwOjEycHg7YWxpZ24taXRlbXM6Y2VudGVyO3BhZGRpbmc6MTFweCAxMnB4O2JvcmRlci1yYWRpdXM6MTBweDsKICAg"
    "IGJhY2tncm91bmQ6dmFyKC0tc3VyZmFjZS0yKTtib3JkZXItbGVmdDozcHggc29saWQgdmFyKC0tYm9yZGVyKTttYXJnaW4tYm90"
    "dG9tOjhweH0KICAuc3RlcDpsYXN0LWNoaWxke21hcmdpbi1ib3R0b206MH0KICAuc3RlcC5oaXtib3JkZXItbGVmdC1jb2xvcjp2"
    "YXIoLS1kb3duKTtiYWNrZ3JvdW5kOiNmYmYwZWR9CiAgLnN0ZXAubWlke2JvcmRlci1sZWZ0LWNvbG9yOnZhcigtLWFjY2VudCk7"
    "YmFja2dyb3VuZDp2YXIoLS1hY2NlbnQtc29mdCl9CiAgLnN0ZXAubG97Ym9yZGVyLWxlZnQtY29sb3I6dmFyKC0tdXApO2JhY2tn"
    "cm91bmQ6I2VmZjVmMH0KICAuc3RlcCAucHtmb250LWZhbWlseTp2YXIoLS1tb25vKTtmb250LXNpemU6MTZweDtmb250LXdlaWdo"
    "dDo2MDA7CiAgICBmb250LXZhcmlhbnQtbnVtZXJpYzp0YWJ1bGFyLW51bXM7bWluLXdpZHRoOjY2cHh9CiAgLnN0ZXAgLnR7Zm9u"
    "dC1zaXplOjEzcHg7bGluZS1oZWlnaHQ6MS4zNX0KICAuc3RlcCAudCBie2Rpc3BsYXk6YmxvY2s7Zm9udC1zaXplOjEyLjVweDtm"
    "b250LXdlaWdodDo2MDA7bWFyZ2luLWJvdHRvbToxcHh9CiAgLnN0ZXAgLnQgc3Bhbntjb2xvcjp2YXIoLS1pbmstZGltKTtmb250"
    "LXNpemU6MTJweH0KCiAgLnJvd3tkaXNwbGF5OmZsZXg7anVzdGlmeS1jb250ZW50OnNwYWNlLWJldHdlZW47YWxpZ24taXRlbXM6"
    "YmFzZWxpbmU7Z2FwOjEycHg7CiAgICBwYWRkaW5nOjEwcHggMDtib3JkZXItYm90dG9tOjFweCBzb2xpZCB2YXIoLS1ib3JkZXIp"
    "fQogIC5yb3c6bGFzdC1jaGlsZHtib3JkZXItYm90dG9tOm5vbmU7cGFkZGluZy1ib3R0b206MH0KICAucm93IC5ya3tmb250LXNp"
    "emU6MTRweDtjb2xvcjp2YXIoLS1pbmstZGltKTtmbGV4OjE7bWluLXdpZHRoOjB9CiAgLnJvdyAucnZ7Zm9udC1mYW1pbHk6dmFy"
    "KC0tbW9ubyk7Zm9udC1zaXplOjE1cHg7Zm9udC13ZWlnaHQ6NjAwO2ZvbnQtdmFyaWFudC1udW1lcmljOnRhYnVsYXItbnVtc30K"
    "CiAgLm1zZ3tiYWNrZ3JvdW5kOiNmZGY2ZjE7Ym9yZGVyOjFweCBzb2xpZCAjZThjOWI4O2JvcmRlci1yYWRpdXM6MTJweDtwYWRk"
    "aW5nOjE1cHggMTZweDsKICAgIGZvbnQtc2l6ZToxMy41cHg7Y29sb3I6dmFyKC0taW5rLWRpbSk7bWFyZ2luLWJvdHRvbToxM3B4"
    "O2xpbmUtaGVpZ2h0OjEuNTV9CiAgLm1zZyBie2NvbG9yOnZhcigtLWluayl9CiAgLm1zZyBjb2Rle2ZvbnQtZmFtaWx5OnZhcigt"
    "LW1vbm8pO2ZvbnQtc2l6ZToxMnB4O2JhY2tncm91bmQ6I2ZmZjtwYWRkaW5nOjJweCA2cHg7CiAgICBib3JkZXItcmFkaXVzOjRw"
    "eDtib3JkZXI6MXB4IHNvbGlkIHZhcigtLWJvcmRlcil9CgogIGZvb3Rlcntmb250LXNpemU6MTEuNXB4O2NvbG9yOnZhcigtLWlu"
    "ay1mYWludCk7dGV4dC1hbGlnbjpjZW50ZXI7bGluZS1oZWlnaHQ6MS43OwogICAgYm9yZGVyLXRvcDoxcHggc29saWQgdmFyKC0t"
    "Ym9yZGVyKTtwYWRkaW5nLXRvcDoxNHB4O21hcmdpbi10b3A6MjBweH0KICBmb290ZXIgYntjb2xvcjp2YXIoLS1pbmstZGltKX0K"
    "ICAuaGlkZXtkaXNwbGF5Om5vbmV9Cjwvc3R5bGU+CjwvaGVhZD4KPGJvZHk+Cgo8ZGl2IGNsYXNzPSJiYXIiPgogIDxkaXYgY2xh"
    "c3M9ImJhci1pbiI+CiAgICA8ZGl2IGNsYXNzPSJicmFuZCI+TklGVFkgQWxhZGRpbjxzbWFsbD5saXZlIHNjYWxwaW5nPC9zbWFs"
    "bD48L2Rpdj4KICAgIDxkaXYgY2xhc3M9InNwYWNlciI+PC9kaXY+CiAgICA8ZGl2IGNsYXNzPSJzdGF0dXMiIGlkPSJzdGF0dXMi"
    "PjxzcGFuIGNsYXNzPSJkb3Qgd2FybiI+PC9zcGFuPmNvbm5lY3Rpbmc8L2Rpdj4KICAgIDxidXR0b24gaWQ9ImF1dG8iIGNsYXNz"
    "PSJnaG9zdCBvbiIgdGl0bGU9ImF1dG8gcmVmcmVzaCBldmVyeSA2MHMiPkFVVE88L2J1dHRvbj4KICAgIDxidXR0b24gaWQ9InJl"
    "ZnJlc2giPlJFRlJFU0g8L2J1dHRvbj4KICA8L2Rpdj4KPC9kaXY+Cgo8ZGl2IGNsYXNzPSJ3cmFwIj4KCiAgPGRpdiBjbGFzcz0i"
    "bXNnIGhpZGUiIGlkPSJjb25uZWN0TXNnIj4KICAgIDxiPk5vdCBjb25uZWN0ZWQgdG8gdGhlIGRhdGEgc2VydmVyLjwvYj48YnI+"
    "CiAgICBPcGVuIHRoaXMgcGFnZSBieSBzdGFydGluZyB0aGUgYXBwLCBub3QgYnkgZG91YmxlLWNsaWNraW5nIHRoZSBmaWxlOjxi"
    "cj4KICAgIDxjb2RlPnB5dGhvbjMgbmlmdHlfYXBwLnB5PC9jb2RlPiB0aGVuIGdvIHRvIDxjb2RlPmh0dHA6Ly9sb2NhbGhvc3Q6"
    "ODc3NzwvY29kZT4KICA8L2Rpdj4KCiAgPGRpdiBjbGFzcz0iaGVybyI+CiAgICA8ZGl2IGNsYXNzPSJsYmwiPk5JRlRZIDUwIOKA"
    "lCByaWdodCBub3c8L2Rpdj4KICAgIDxkaXYgY2xhc3M9InByaWNlIiBpZD0ic3BvdCI+4oCUPC9kaXY+CiAgICA8ZGl2IGNsYXNz"
    "PSJkZWx0YSIgaWQ9ImRlbHRhIj53YWl0aW5nIGZvciBmaXJzdCBwdWxsPC9kaXY+CiAgICA8ZGl2IGNsYXNzPSJzdWIiIGlkPSJz"
    "dWIiPjwvZGl2PgogIDwvZGl2PgoKICA8ZGl2IGNsYXNzPSJjYXJkIj4KICAgIDxkaXYgY2xhc3M9InNlYyI+U2NhbHAgcmVhZCDi"
    "gJQgMSBtaW51dGU8L2Rpdj4KICAgIDxkaXYgY2xhc3M9ImJpYXMiPgogICAgICA8c3BhbiBjbGFzcz0icGlsbCBuIiBpZD0iYmlh"
    "c1BpbGwiPk5FVVRSQUw8L3NwYW4+CiAgICAgIDxzcGFuIGNsYXNzPSJzYyIgaWQ9ImJpYXNTY29yZSI+PC9zcGFuPgogICAgPC9k"
    "aXY+CiAgICA8dWwgY2xhc3M9IndoeSIgaWQ9ImJpYXNXaHkiPjwvdWw+CiAgICA8ZGl2IGNsYXNzPSJydWxlIiBpZD0iYmlhc1J1"
    "bGUiPjwvZGl2PgogIDwvZGl2PgoKICA8ZGl2IGNsYXNzPSJjYXJkIj4KICAgIDxkaXYgY2xhc3M9InNlYyI+UHJpY2Ug4oCUIGxh"
    "c3QgMS1taW51dGUgc2FtcGxlczwvZGl2PgogICAgPHN2ZyBjbGFzcz0ic3BhcmsiIGlkPSJzcGFyayIgcHJlc2VydmVBc3BlY3RS"
    "YXRpbz0ibm9uZSI+PC9zdmc+CiAgICA8ZGl2IGNsYXNzPSJzdGF0cyI+CiAgICAgIDxkaXYgY2xhc3M9InN0YXQiPjxkaXYgY2xh"
    "c3M9Im4iIGlkPSJlbWE5Ij7igJQ8L2Rpdj48ZGl2IGNsYXNzPSJjIj5hdmcgOTwvZGl2PjwvZGl2PgogICAgICA8ZGl2IGNsYXNz"
    "PSJzdGF0Ij48ZGl2IGNsYXNzPSJuIiBpZD0iZW1hMjEiPuKAlDwvZGl2PjxkaXYgY2xhc3M9ImMiPmF2ZyAyMTwvZGl2PjwvZGl2"
    "PgogICAgICA8ZGl2IGNsYXNzPSJzdGF0Ij48ZGl2IGNsYXNzPSJuIiBpZD0icnNpIj7igJQ8L2Rpdj48ZGl2IGNsYXNzPSJjIj5y"
    "c2kgMTQ8L2Rpdj48L2Rpdj4KICAgIDwvZGl2PgogIDwvZGl2PgoKICA8ZGl2IGNsYXNzPSJjYXJkIj4KICAgIDxkaXYgY2xhc3M9"
    "InNlYyI+V2hvIG1vdmVkIOKAlCBPSSBjaGFuZ2UgbGFzdCBwdWxsPC9kaXY+CiAgICA8ZGl2IGlkPSJvaVN0cmlwIj48ZGl2IGNs"
    "YXNzPSJyb3ciPjxzcGFuIGNsYXNzPSJyayI+d2FpdGluZyBmb3IgYSBzZWNvbmQgcHVsbCB0byBjb21wYXJlPC9zcGFuPjwvZGl2"
    "PjwvZGl2PgogIDwvZGl2PgoKICA8ZGl2IGNsYXNzPSJjYXJkIj4KICAgIDxkaXYgY2xhc3M9InNlYyI+VGhyZWUgbGV2ZWxzIHRo"
    "YXQgbWF0dGVyPC9kaXY+CiAgICA8ZGl2IGlkPSJsYWRkZXIiPjwvZGl2PgogIDwvZGl2PgoKICA8ZGl2IGNsYXNzPSJjYXJkIj4K"
    "ICAgIDxkaXYgY2xhc3M9InNlYyI+V2hhdCBvcHRpb25zIGV4cGVjdCBieSAzOjMwIHBtPC9kaXY+CiAgICA8ZGl2IGNsYXNzPSJy"
    "b3ciPjxzcGFuIGNsYXNzPSJyayIgaWQ9ImtCYW5kIj5saWtlbHkgc3dpbmc8L3NwYW4+PHNwYW4gY2xhc3M9InJ2IiBpZD0idkJh"
    "bmQiPuKAlDwvc3Bhbj48L2Rpdj4KICAgIDxkaXYgY2xhc3M9InJvdyI+PHNwYW4gY2xhc3M9InJrIiBpZD0ia01pZCI+c3RheXMg"
    "aW4gdGhlIG1pZGRsZSBiYW5kPC9zcGFuPjxzcGFuIGNsYXNzPSJydiIgaWQ9InZNaWQiPuKAlDwvc3Bhbj48L2Rpdj4KICAgIDxk"
    "aXYgY2xhc3M9InJvdyI+PHNwYW4gY2xhc3M9InJrIiBpZD0ia0hpIj5icmVha3MgYWJvdmU8L3NwYW4+PHNwYW4gY2xhc3M9InJ2"
    "IHVwIiBpZD0idkhpIj7igJQ8L3NwYW4+PC9kaXY+CiAgICA8ZGl2IGNsYXNzPSJyb3ciPjxzcGFuIGNsYXNzPSJyayIgaWQ9ImtM"
    "byI+YnJlYWtzIGJlbG93PC9zcGFuPjxzcGFuIGNsYXNzPSJydiBkb3duIiBpZD0idkxvIj7igJQ8L3NwYW4+PC9kaXY+CiAgPC9k"
    "aXY+CgogIDxmb290ZXI+CiAgICA8Yj5BbmFseXNpcywgbm90IGludmVzdG1lbnQgYWR2aWNlLjwvYj4gTm8gYnV5IG9yIHNlbGwg"
    "Y2FsbHMuPGJyPgogICAgRGF0YSBwdWxsZWQgZnJvbSBOU0UgYnkgeW91ciBvd24gbWFjaGluZS4gTm90aGluZyBpcyBlc3RpbWF0"
    "ZWQuPGJyPgogICAgPHNwYW4gaWQ9ImZvb3RUcyI+4oCUPC9zcGFuPiDCtyBub3QgYSBwcm92ZW4gc3lzdGVtOiAwIHNpZ25hbHMg"
    "c2NvcmVkIHNvIGZhcgogIDwvZm9vdGVyPgo8L2Rpdj4KCjxzY3JpcHQ+CmNvbnN0ICQgPSBpZCA9PiBkb2N1bWVudC5nZXRFbGVt"
    "ZW50QnlJZChpZCk7CmxldCBhdXRvID0gdHJ1ZSwgdGltZXIgPSBudWxsLCBidXN5ID0gZmFsc2U7CgpmdW5jdGlvbiBmbXRQY3Qo"
    "dil7IHJldHVybiAodj49MD8nKyc6JycpICsgdi50b0ZpeGVkKDIpICsgJyUnOyB9CmZ1bmN0aW9uIG5mKHYpeyByZXR1cm4gdj09"
    "bnVsbCA/ICfigJQnIDogdi50b0xvY2FsZVN0cmluZygnZW4tSU4nKTsgfQpmdW5jdGlvbiBjbHModil7IHJldHVybiB2PjAgPyAn"
    "dXAnIDogKHY8MCA/ICdkb3duJyA6ICdmbGF0Jyk7IH0KCmZ1bmN0aW9uIGRyYXdTcGFyayhzZXJpZXMpewogIGNvbnN0IGVsID0g"
    "JCgnc3BhcmsnKTsKICBpZighc2VyaWVzIHx8IHNlcmllcy5sZW5ndGggPCAyKXsgZWwuaW5uZXJIVE1MPScnOyByZXR1cm47IH0K"
    "ICBjb25zdCB2YWxzID0gc2VyaWVzLm1hcChwPT5wLnNwb3QpOwogIGNvbnN0IG1pbiA9IE1hdGgubWluKC4uLnZhbHMpLCBtYXgg"
    "PSBNYXRoLm1heCguLi52YWxzKTsKICBjb25zdCBXID0gMTAwLCBIID0gMTAwLCBwYWQgPSA2OwogIGNvbnN0IGZsYXQgPSAobWF4"
    "LW1pbikgPCAxZS05OwogIGNvbnN0IHJuZyA9IChtYXgtbWluKSB8fCAxOwogIGNvbnN0IHB0cyA9IHZhbHMubWFwKCh2LGkpPT57"
    "CiAgICBjb25zdCB4ID0gcGFkICsgKGkvKHZhbHMubGVuZ3RoLTEpKSooVy0yKnBhZCk7CiAgICBjb25zdCB5ID0gZmxhdCA/IEgv"
    "MiA6IEggLSBwYWQgLSAoKHYtbWluKS9ybmcpKihILTIqcGFkKTsKICAgIHJldHVybiB4LnRvRml4ZWQoMikrJywnK3kudG9GaXhl"
    "ZCgyKTsKICB9KS5qb2luKCcgJyk7CiAgY29uc3QgdXAgPSB2YWxzW3ZhbHMubGVuZ3RoLTFdID49IHZhbHNbMF07CiAgY29uc3Qg"
    "Y29sID0gdXAgPyAndmFyKC0tdXApJyA6ICd2YXIoLS1kb3duKSc7CiAgZWwuc2V0QXR0cmlidXRlKCd2aWV3Qm94JywgYDAgMCAk"
    "e1d9ICR7SH1gKTsKICBlbC5pbm5lckhUTUwgPQogICAgYDxwb2x5bGluZSBwb2ludHM9IiR7cHRzfSIgZmlsbD0ibm9uZSIgc3Ry"
    "b2tlPSIke2NvbH0iIHN0cm9rZS13aWR0aD0iMS42IgogICAgICAgdmVjdG9yLWVmZmVjdD0ibm9uLXNjYWxpbmctc3Ryb2tlIiBz"
    "dHJva2UtbGluZWpvaW49InJvdW5kIi8+YCArCiAgICBgPGxpbmUgeDE9IjAiIHkxPSIkeyhILXBhZCkudG9GaXhlZCgxKX0iIHgy"
    "PSIke1d9IiB5Mj0iJHsoSC1wYWQpLnRvRml4ZWQoMSl9IgogICAgICAgc3Ryb2tlPSJ2YXIoLS1ib3JkZXIpIiBzdHJva2Utd2lk"
    "dGg9IjEiIHZlY3Rvci1lZmZlY3Q9Im5vbi1zY2FsaW5nLXN0cm9rZSIvPmA7Cn0KCmZ1bmN0aW9uIGRyYXdPaShuZWFyLCBhdG0s"
    "IGRjZSwgZHBlKXsKICBjb25zdCBib3ggPSAkKCdvaVN0cmlwJyk7CiAgaWYoIW5lYXIgfHwgIW5lYXIubGVuZ3RoKXsKICAgIGJv"
    "eC5pbm5lckhUTUwgPSAnPGRpdiBjbGFzcz0icm93Ij48c3BhbiBjbGFzcz0icmsiPm5vIHN0cmlrZSBkYXRhPC9zcGFuPjwvZGl2"
    "Pic7CiAgICByZXR1cm47CiAgfQogIGNvbnN0IG1vdmVkID0gbmVhci5maWx0ZXIocj0+ci5jZV9kZWx0YSB8fCByLnBlX2RlbHRh"
    "KS5sZW5ndGg7CiAgaWYoIW1vdmVkKXsKICAgIGNvbnN0IGNoYWluID0gKGRjZSE9bnVsbCB8fCBkcGUhPW51bGwpCiAgICAgID8g"
    "YDxkaXYgY2xhc3M9InJvdyI+PHNwYW4gY2xhc3M9InJrIj53aG9sZSBjaGFpbiBzaW5jZSBsYXN0IHB1bGw8L3NwYW4+CiAgICAg"
    "ICAgICAgPHNwYW4gY2xhc3M9InJ2Ij5jYWxscyAke2RjZT09bnVsbD8n4oCUJzooZGNlPjA/JysnOicnKStuZihkY2UpfSDCtyBw"
    "dXRzICR7ZHBlPT1udWxsPyfigJQnOihkcGU+MD8nKyc6JycpK25mKGRwZSl9PC9zcGFuPjwvZGl2PmAKICAgICAgOiAnJzsKICAg"
    "IGJveC5pbm5lckhUTUwgPSBgPGRpdiBjbGFzcz0icm93Ij48c3BhbiBjbGFzcz0icmsiPk5vIGNoYW5nZSBhdCB0aGUgbW9uZXkg"
    "c2luY2UgdGhlIGxhc3QgcHVsbCDigJQKICAgICAgICBOU0UgaGFzIG5vdCByZXB1Ymxpc2hlZCB0aGUgY2hhaW4geWV0LiBQcmVz"
    "cyBSRUZSRVNIIGFnYWluIGluIGEgbWludXRlLjwvc3Bhbj48L2Rpdj5gICsgY2hhaW47CiAgICByZXR1cm47CiAgfQogIGxldCBt"
    "YXggPSAxOwogIG5lYXIuZm9yRWFjaChyPT57CiAgICBtYXggPSBNYXRoLm1heChtYXgsIE1hdGguYWJzKHIuY2VfZGVsdGF8fDAp"
    "LCBNYXRoLmFicyhyLnBlX2RlbHRhfHwwKSk7CiAgfSk7CiAgYm94LmlubmVySFRNTCA9IG5lYXIubWFwKHI9PnsKICAgIGNvbnN0"
    "IGNkID0gci5jZV9kZWx0YSwgcGQgPSByLnBlX2RlbHRhOwogICAgY29uc3QgY3cgPSBjZD09bnVsbCA/IDAgOiBNYXRoLm1heCgx"
    "LCBNYXRoLmFicyhjZCkvbWF4KjUyKTsKICAgIGNvbnN0IHB3ID0gcGQ9PW51bGwgPyAwIDogTWF0aC5tYXgoMSwgTWF0aC5hYnMo"
    "cGQpL21heCo1Mik7CiAgICBjb25zdCBpc0F0bSA9IHIuc3RyaWtlID09PSBhdG07CiAgICByZXR1cm4gYDxkaXYgY2xhc3M9Im9p"
    "cm93ICR7aXNBdG0/J2F0bSc6Jyd9Ij4KICAgICAgPGRpdiBjbGFzcz0idiBsIj4keyFjZD8nwrcnOihjZD4wPycrJzonJykrbmYo"
    "Y2QpfTwvZGl2PgogICAgICA8ZGl2IGNsYXNzPSJiYXJzIj4KICAgICAgICA8ZGl2IGNsYXNzPSJiICR7Y2Q+PTA/J3AnOidtJ30i"
    "IHN0eWxlPSJ3aWR0aDoke2N3fSUiPjwvZGl2PgogICAgICAgIDxkaXYgY2xhc3M9ImsiPiR7ci5zdHJpa2V9PC9kaXY+CiAgICAg"
    "ICAgPGRpdiBjbGFzcz0iYiAke3BkPj0wPydwJzonbSd9IiBzdHlsZT0id2lkdGg6JHtwd30lIj48L2Rpdj4KICAgICAgPC9kaXY+"
    "CiAgICAgIDxkaXYgY2xhc3M9InYiPiR7IXBkPyfCtyc6KHBkPjA/JysnOicnKStuZihwZCl9PC9kaXY+CiAgICA8L2Rpdj5gOwog"
    "IH0pLmpvaW4oJycpICsKICBgPGRpdiBjbGFzcz0ib2lyb3ciIHN0eWxlPSJib3JkZXI6bm9uZTtwYWRkaW5nLXRvcDo5cHg7Y29s"
    "b3I6dmFyKC0taW5rLWZhaW50KTtmb250LXNpemU6MTBweCI+CiAgICAgPGRpdiBjbGFzcz0idiBsIj5DQUxMUzwvZGl2PjxkaXYg"
    "Y2xhc3M9ImsiPnN0cmlrZTwvZGl2PjxkaXYgY2xhc3M9InYiPlBVVFM8L2Rpdj4KICAgPC9kaXY+YDsKfQoKZnVuY3Rpb24gcmVu"
    "ZGVyKHMpewogIGlmKHMuZXJyb3IgJiYgIXMuc3BvdCl7CiAgICAkKCdzdGF0dXMnKS5pbm5lckhUTUwgPSAnPHNwYW4gY2xhc3M9"
    "ImRvdCBiYWQiPjwvc3Bhbj5ubyBkYXRhJzsKICAgICQoJ2Nvbm5lY3RNc2cnKS5jbGFzc0xpc3QucmVtb3ZlKCdoaWRlJyk7CiAg"
    "ICAkKCdzdWInKS50ZXh0Q29udGVudCA9IHMuZXJyb3I7CiAgICByZXR1cm47CiAgfQogICQoJ2Nvbm5lY3RNc2cnKS5jbGFzc0xp"
    "c3QuYWRkKCdoaWRlJyk7CiAgY29uc3Qgc3RhbGUgPSBzLnN0YWxlOwogIGNvbnN0IGFnZSA9IHMuYWdlX3NlYzsKICAkKCdzdGF0"
    "dXMnKS5pbm5lckhUTUwgPSBzdGFsZQogICAgPyBgPHNwYW4gY2xhc3M9ImRvdCBiYWQiPjwvc3Bhbj5zdGFsZSAke2FnZSE9bnVs"
    "bD9NYXRoLnJvdW5kKGFnZS82MCkrJyBtaW4nOic/J31gCiAgICA6IGA8c3BhbiBjbGFzcz0iZG90Ij48L3NwYW4+JHtzLmNvbGxl"
    "Y3RlZF90cy5zbGljZSgxMSwxOSl9YDsKCiAgJCgnc3BvdCcpLnRleHRDb250ZW50ID0gcy5zcG90LnRvTG9jYWxlU3RyaW5nKCdl"
    "bi1JTicse21pbmltdW1GcmFjdGlvbkRpZ2l0czoyLG1heGltdW1GcmFjdGlvbkRpZ2l0czoyfSk7CiAgY29uc3QgZCA9ICQoJ2Rl"
    "bHRhJyk7CiAgZC5jbGFzc05hbWUgPSAnZGVsdGEgJyArIGNscyhzLnBjdCk7CiAgZC50ZXh0Q29udGVudCA9IChzLnBjdD49MD8n"
    "4payICc6J+KWvCAnKSArIGZtdFBjdChzLnBjdCkgKyAnIHRvZGF5JzsKCiAgY29uc3QgYml0cyA9IFtdOwogIGlmKHMucmFuZ2Vf"
    "cG9zIT1udWxsKSBiaXRzLnB1c2goYCR7cy5yYW5nZV9wb3N9JSB1cCB0b2RheSdzIHJhbmdlYCk7CiAgaWYocy52aXghPW51bGwp"
    "IGJpdHMucHVzaChgVklYICR7cy52aXh9YCk7CiAgaWYocy5hdG1faXYhPW51bGwpIGJpdHMucHVzaChgQVRNIHZvbCAke3MuYXRt"
    "X2l2fSVgKTsKICBpZihzLmV4cGlyeSkgYml0cy5wdXNoKGBleHBpcnkgJHtzLmV4cGlyeX1gKTsKICAkKCdzdWInKS50ZXh0Q29u"
    "dGVudCA9IGJpdHMuam9pbignIMK3ICcpOwoKICAvLyBiaWFzCiAgY29uc3QgcGlsbCA9ICQoJ2JpYXNQaWxsJyk7CiAgcGlsbC50"
    "ZXh0Q29udGVudCA9IHMuYmlhczsKICBwaWxsLmNsYXNzTmFtZSA9ICdwaWxsICcgKyAocy5iaWFzPT09J1VQIExFQU4nPyd1Jzoo"
    "cy5iaWFzPT09J0RPV04gTEVBTic/J2QnOiduJykpOwogICQoJ2JpYXNTY29yZScpLnRleHRDb250ZW50ID0gYHNjb3JlICR7cy5i"
    "aWFzX3Njb3JlPjA/JysnOicnfSR7cy5iaWFzX3Njb3JlfSBvZiDCsTNgOwogICQoJ2JpYXNXaHknKS5pbm5lckhUTUwgPSAocy5i"
    "aWFzX3JlYXNvbnN8fFtdKS5tYXAocj0+YDxsaT4ke3J9PC9saT5gKS5qb2luKCcnKTsKICAkKCdiaWFzUnVsZScpLnRleHRDb250"
    "ZW50ID0gcy5iaWFzX25vdGUgKyBgIFNhbXBsZXM6ICR7cy5zYW1wbGVzfHwwfS5gICsgKHN0YWxlPycgREFUQSBJUyBTVEFMRS4n"
    "OicnKTsKCiAgLy8gc3RhdHMKICAkKCdlbWE5JykudGV4dENvbnRlbnQgPSBzLmVtYTk9PW51bGw/J+KAlCc6cy5lbWE5LnRvTG9j"
    "YWxlU3RyaW5nKCdlbi1JTicpOwogICQoJ2VtYTIxJykudGV4dENvbnRlbnQgPSBzLmVtYTIxPT1udWxsPyfigJQnOnMuZW1hMjEu"
    "dG9Mb2NhbGVTdHJpbmcoJ2VuLUlOJyk7CiAgJCgncnNpJykudGV4dENvbnRlbnQgPSBzLnJzaT09bnVsbD8n4oCUJzpzLnJzaTsK"
    "ICBkcmF3U3Bhcmsocy5zZXJpZXMpOwoKICBkcmF3T2kocy5uZWFyLCBzLmF0bSwgcy5kX2NlX29pLCBzLmRfcGVfb2kpOwoKICAv"
    "LyBsYWRkZXIKICBjb25zdCByZXMgPSAocy53YWxsc19yZXMmJnMud2FsbHNfcmVzWzBdKSB8fCBudWxsOwogIGNvbnN0IHN1cCA9"
    "IChzLndhbGxzX3N1cCYmcy53YWxsc19zdXBbMF0pIHx8IG51bGw7CiAgbGV0IGxhZCA9ICcnOwogIGlmKHJlcykgbGFkICs9IGA8"
    "ZGl2IGNsYXNzPSJzdGVwIGhpIj48ZGl2IGNsYXNzPSJwIj4ke25mKHJlc1swXSl9PC9kaXY+CiAgICAgIDxkaXYgY2xhc3M9InQi"
    "PjxiPkNlaWxpbmc8L2I+PHNwYW4+JHtuZihyZXNbMl0pfSBjYWxsIGNvbnRyYWN0cyBhZGRlZCBoZXJlIHRvZGF5LiBIYXJkIHRv"
    "IHBhc3MuPC9zcGFuPjwvZGl2PjwvZGl2PmA7CiAgaWYocy5waW4pIGxhZCArPSBgPGRpdiBjbGFzcz0ic3RlcCBtaWQiPjxkaXYg"
    "Y2xhc3M9InAiPiR7bmYocy5waW4pfTwvZGl2PgogICAgICA8ZGl2IGNsYXNzPSJ0Ij48Yj5NYWduZXQ8L2I+PHNwYW4+V2hlcmUg"
    "dGhlIG9wdGlvbiBtYXRocyBwdWxscyBwcmljZS4gTWF4IHBhaW4gJHtuZihzLm1heF9wYWluKX0uPC9zcGFuPjwvZGl2PjwvZGl2"
    "PmA7CiAgaWYoc3VwKSBsYWQgKz0gYDxkaXYgY2xhc3M9InN0ZXAgbG8iPjxkaXYgY2xhc3M9InAiPiR7bmYoc3VwWzBdKX08L2Rp"
    "dj4KICAgICAgPGRpdiBjbGFzcz0idCI+PGI+Rmxvb3I8L2I+PHNwYW4+JHtuZihzdXBbMl0pfSBwdXQgY29udHJhY3RzIGFkZGVk"
    "IGhlcmUgdG9kYXkuPC9zcGFuPjwvZGl2PjwvZGl2PmA7CiAgJCgnbGFkZGVyJykuaW5uZXJIVE1MID0gbGFkIHx8ICc8ZGl2IGNs"
    "YXNzPSJyb3ciPjxzcGFuIGNsYXNzPSJyayI+bGV2ZWxzIHVuYXZhaWxhYmxlPC9zcGFuPjwvZGl2Pic7CgogIC8vIGV4cGVjdGF0"
    "aW9uCiAgJCgna0JhbmQnKS50ZXh0Q29udGVudCA9IHMuc2lnbWFfcHRzID8gYGxpa2VseSBzd2luZyDCsSAke3Muc2lnbWFfcHRz"
    "fSBwdHNgIDogJ2xpa2VseSBzd2luZyc7CiAgJCgndkJhbmQnKS50ZXh0Q29udGVudCA9IHMuYmFuZCA/IGAke25mKHMuYmFuZFsw"
    "XSl9IOKAkyAke25mKHMuYmFuZFsxXSl9YCA6ICfigJQnOwogICQoJ2tNaWQnKS50ZXh0Q29udGVudCA9IGBzdGF5cyBiZXR3ZWVu"
    "ICR7bmYocy5sdmxfbG8pfSBhbmQgJHtuZihzLmx2bF9oaSl9YDsKICAkKCd2TWlkJykudGV4dENvbnRlbnQgPSBzLnBfbWlkPT1u"
    "dWxsPyfigJQnOnMucF9taWQrJyUnOwogICQoJ2tIaScpLnRleHRDb250ZW50ID0gYGJyZWFrcyBhYm92ZSAke25mKHMubHZsX2hp"
    "KX1gOwogICQoJ3ZIaScpLnRleHRDb250ZW50ID0gcy5wX2hpPT1udWxsPyfigJQnOnMucF9oaSsnJSc7CiAgJCgna0xvJykudGV4"
    "dENvbnRlbnQgPSBgYnJlYWtzIGJlbG93ICR7bmYocy5sdmxfbG8pfWA7CiAgJCgndkxvJykudGV4dENvbnRlbnQgPSBzLnBfbG89"
    "PW51bGw/J+KAlCc6cy5wX2xvKyclJzsKCiAgJCgnZm9vdFRzJykudGV4dENvbnRlbnQgPSBgU25hcHNob3QgJHtzLmNvbGxlY3Rl"
    "ZF90c30gSVNUIMK3IGNoYWluICR7cy5jaGFpbl90c3x8J+KAlCd9IElTVGA7Cn0KCmFzeW5jIGZ1bmN0aW9uIHB1bGwoKXsKICBp"
    "ZihidXN5KSByZXR1cm47CiAgYnVzeSA9IHRydWU7CiAgJCgncmVmcmVzaCcpLmRpc2FibGVkID0gdHJ1ZTsKICAkKCdyZWZyZXNo"
    "JykudGV4dENvbnRlbnQgPSAnUFVMTElORyc7CiAgdHJ5ewogICAgY29uc3QgciA9IGF3YWl0IGZldGNoKCcvYXBpL3NuYXBzaG90"
    "Jywge2NhY2hlOiduby1zdG9yZSd9KTsKICAgIGNvbnN0IHMgPSBhd2FpdCByLmpzb24oKTsKICAgIHJlbmRlcihzKTsKICB9Y2F0"
    "Y2goZSl7CiAgICAkKCdzdGF0dXMnKS5pbm5lckhUTUwgPSAnPHNwYW4gY2xhc3M9ImRvdCBiYWQiPjwvc3Bhbj5vZmZsaW5lJzsK"
    "ICAgICQoJ2Nvbm5lY3RNc2cnKS5jbGFzc0xpc3QucmVtb3ZlKCdoaWRlJyk7CiAgfWZpbmFsbHl7CiAgICBidXN5ID0gZmFsc2U7"
    "CiAgICAkKCdyZWZyZXNoJykuZGlzYWJsZWQgPSBmYWxzZTsKICAgICQoJ3JlZnJlc2gnKS50ZXh0Q29udGVudCA9ICdSRUZSRVNI"
    "JzsKICB9Cn0KCmZ1bmN0aW9uIHNldEF1dG8ob24pewogIGF1dG8gPSBvbjsKICAkKCdhdXRvJykuY2xhc3NMaXN0LnRvZ2dsZSgn"
    "b24nLCBvbik7CiAgaWYodGltZXIpIGNsZWFySW50ZXJ2YWwodGltZXIpOwogIHRpbWVyID0gb24gPyBzZXRJbnRlcnZhbChwdWxs"
    "LCA2MDAwMCkgOiBudWxsOwp9CgokKCdyZWZyZXNoJykuYWRkRXZlbnRMaXN0ZW5lcignY2xpY2snLCBwdWxsKTsKJCgnYXV0bycp"
    "LmFkZEV2ZW50TGlzdGVuZXIoJ2NsaWNrJywgKCk9PnNldEF1dG8oIWF1dG8pKTsKCmlmKGxvY2F0aW9uLnByb3RvY29sID09PSAn"
    "ZmlsZTonKXsKICAkKCdjb25uZWN0TXNnJykuY2xhc3NMaXN0LnJlbW92ZSgnaGlkZScpOwogICQoJ3N0YXR1cycpLmlubmVySFRN"
    "TCA9ICc8c3BhbiBjbGFzcz0iZG90IGJhZCI+PC9zcGFuPm5vIHNlcnZlcic7Cn1lbHNlewogIHB1bGwoKTsKICBzZXRBdXRvKHRy"
    "dWUpOwp9Cjwvc2NyaXB0Pgo8L2JvZHk+CjwvaHRtbD4K"
)
HTML_BYTES = _b64.b64decode(_HTML_B64)
def _db_path():
    """Hosts often give an ephemeral or read-only working directory. Fall back to /tmp."""
    preferred = os.environ.get("NIFTY_DB") or os.path.join(HERE, "nifty_app.db")
    for cand in (preferred, "/tmp/nifty_aladdin.db"):
        try:
            c = sqlite3.connect(cand)
            c.execute("PRAGMA user_version")
            c.close()
            return cand
        except Exception:
            continue
    return "/tmp/nifty_aladdin.db"


DB_FILE = _db_path()
PORT = int(os.environ.get("PORT", "8777"))

IST = timezone(timedelta(hours=5, minutes=30))
RF = 0.065              # assumed risk-free rate, stated everywhere it is used
DAY_BASIS = 365.0
SESSION_MIN = 375.0     # 09:15 - 15:30

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/option-chain",
}

STATE = {"last": None, "prev": None, "series": [], "lock": threading.Lock(), "err": None}


# ---------------------------------------------------------------- helpers
def now_ist():
    return datetime.now(IST)


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def ncdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def npdf(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


def greeks(S, K, T, sigma, cp=1):
    """Black-Scholes. cp=+1 call, -1 put. Returns None if inputs unusable."""
    if not S or not K or not T or T <= 0 or not sigma or sigma <= 0:
        return None
    try:
        d1 = (math.log(S / K) + (RF + 0.5 * sigma * sigma) * T) / (sigma * math.sqrt(T))
        d2 = d1 - sigma * math.sqrt(T)
        gamma = npdf(d1) / (S * sigma * math.sqrt(T))
        theta = (-(S * npdf(d1) * sigma) / (2 * math.sqrt(T))
                 - cp * RF * K * math.exp(-RF * T) * ncdf(cp * d2)) / DAY_BASIS
        vega = S * npdf(d1) * math.sqrt(T) / 100.0
        delta = ncdf(d1) if cp == 1 else ncdf(d1) - 1.0
        return {"delta": round(delta, 4), "gamma": round(gamma, 8),
                "theta": round(theta, 2), "vega": round(vega, 2)}
    except (ValueError, ZeroDivisionError):
        return None


def years_to(expiry_str, ref):
    d = datetime.strptime(expiry_str, "%d-%b-%Y").replace(hour=15, minute=30, tzinfo=IST)
    return (d - ref).total_seconds() / (86400.0 * DAY_BASIS)


def get_json(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def ema(vals, n):
    if len(vals) < n:
        return None
    k = 2.0 / (n + 1)
    e = sum(vals[:n]) / n
    for v in vals[n:]:
        e = v * k + e * (1 - k)
    return e


def rsi(vals, n=14):
    if len(vals) < n + 1:
        return None
    gain = loss = 0.0
    for i in range(1, n + 1):
        d = vals[i] - vals[i - 1]
        gain += max(d, 0)
        loss += max(-d, 0)
    ag, al = gain / n, loss / n
    for i in range(n + 1, len(vals)):
        d = vals[i] - vals[i - 1]
        ag = (ag * (n - 1) + max(d, 0)) / n
        al = (al * (n - 1) + max(-d, 0)) / n
    if al == 0:
        return 100.0
    return round(100 - 100 / (1 + ag / al), 1)


# ---------------------------------------------------------------- storage
def db():
    con = sqlite3.connect(DB_FILE)
    con.execute("""CREATE TABLE IF NOT EXISTS snap(
        ts TEXT PRIMARY KEY, spot REAL, expiry TEXT, chain_ts TEXT,
        atm REAL, iv REAL, straddle REAL, pcr REAL, max_pain REAL,
        d_ce INTEGER, d_pe INTEGER, payload TEXT)""")
    con.commit()
    return con


def save_snap(s):
    try:
        con = db()
        con.execute("INSERT OR REPLACE INTO snap VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (s["collected_ts"], s["spot"], s["expiry"], s["chain_ts"],
                     s["atm"], s["atm_iv"], s["straddle"], s["pcr"], s["max_pain"],
                     s.get("d_ce_oi"), s.get("d_pe_oi"), json.dumps(s)))
        con.commit()
        con.close()
    except Exception as e:
        print("  db save skipped:", e)


def load_series(n=120):
    try:
        con = db()
        rows = con.execute("SELECT ts, spot FROM snap ORDER BY ts DESC LIMIT ?", (n,)).fetchall()
        con.close()
        return [{"ts": r[0], "spot": r[1]} for r in reversed(rows)]
    except Exception:
        return []


# ---------------------------------------------------------------- the pull
def build_snapshot():
    idx = get_json("https://www.nseindia.com/api/allIndices")
    n50 = vix = None
    for row in idx.get("data", []):
        if row.get("indexSymbol") == "NIFTY 50":
            n50 = row
        elif row.get("indexSymbol") == "INDIA VIX":
            vix = row
    if not n50:
        raise RuntimeError("NIFTY 50 missing from allIndices")

    spot = n50["last"]
    spot_ts = idx.get("timestamp")

    # discover the nearest expiry, then pull that chain
    probe = now_ist().strftime("%d-%b-%Y")
    first = get_json("https://www.nseindia.com/api/option-chain-v3"
                     "?type=Indices&symbol=NIFTY&expiry=" + probe)
    exps = first.get("records", {}).get("expiryDates") or []
    if not exps:
        raise RuntimeError("NSE returned no expiries")
    expiry = exps[0]
    chain = first if first.get("records", {}).get("data") else get_json(
        "https://www.nseindia.com/api/option-chain-v3"
        "?type=Indices&symbol=NIFTY&expiry=" + expiry)

    rec = chain.get("records", {})
    rows = rec.get("data", [])
    if not rows:
        raise RuntimeError("chain returned 0 rows for " + expiry)
    chain_ts = rec.get("timestamp")
    S = rec.get("underlyingValue") or spot
    T = years_to(expiry, now_ist())

    strikes = sorted({r["strikePrice"] for r in rows})
    atm = min(strikes, key=lambda k: abs(k - S))

    ce_oi = sum((r.get("CE", {}) or {}).get("openInterest", 0) or 0 for r in rows)
    pe_oi = sum((r.get("PE", {}) or {}).get("openInterest", 0) or 0 for r in rows)

    # max pain
    best, best_val = None, None
    for K in strikes:
        tot = 0.0
        for r in rows:
            c, p = r.get("CE"), r.get("PE")
            if c:
                tot += max(0.0, K - r["strikePrice"]) * (c.get("openInterest") or 0)
            if p:
                tot += max(0.0, r["strikePrice"] - K) * (p.get("openInterest") or 0)
        if best_val is None or tot < best_val:
            best_val, best = tot, K

    # ATM block
    r0 = next((r for r in rows if r["strikePrice"] == atm), {})
    ce, pe = r0.get("CE", {}) or {}, r0.get("PE", {}) or {}
    civ = (ce.get("impliedVolatility") or 0) / 100.0 or None
    piv = (pe.get("impliedVolatility") or 0) / 100.0 or None
    ivs = [v for v in (civ, piv) if v]
    atm_iv = (sum(ivs) / len(ivs)) if ivs else None
    ce_ltp, pe_ltp = ce.get("lastPrice"), pe.get("lastPrice")
    straddle = round(ce_ltp + pe_ltp, 2) if (ce_ltp is not None and pe_ltp is not None) else None
    cg = greeks(S, atm, T, civ, 1)
    pg = greeks(S, atm, T, piv, -1)

    # gamma-weighted OI -> the magnet strike
    gam = []
    for r in rows:
        K = r["strikePrice"]
        c, p = r.get("CE", {}) or {}, r.get("PE", {}) or {}
        gc = greeks(S, K, T, (c.get("impliedVolatility") or 0) / 100.0 or None, 1)
        gp = greeks(S, K, T, (p.get("impliedVolatility") or 0) / 100.0 or None, -1)
        g = 0.0
        if gc:
            g += gc["gamma"] * (c.get("openInterest") or 0)
        if gp:
            g += gp["gamma"] * (p.get("openInterest") or 0)
        gam.append((K, g))
    gam.sort(key=lambda x: -x[1])
    pin = gam[0][0] if gam else None
    tot_gam = sum(g for _, g in gam) or 1
    top5 = round(sum(g for _, g in gam[:5]) / tot_gam * 100, 1)

    # walls
    res = sorted([(r["strikePrice"], (r.get("CE", {}) or {}).get("openInterest", 0) or 0,
                   (r.get("CE", {}) or {}).get("changeinOpenInterest", 0) or 0)
                  for r in rows if r.get("CE")], key=lambda x: -x[1])[:3]
    sup = sorted([(r["strikePrice"], (r.get("PE", {}) or {}).get("openInterest", 0) or 0,
                   (r.get("PE", {}) or {}).get("changeinOpenInterest", 0) or 0)
                  for r in rows if r.get("PE")], key=lambda x: -x[1])[:3]

    # time left in today's session, trading-time basis
    close = now_ist().replace(hour=15, minute=30, second=0, microsecond=0)
    rem_min = max((close - now_ist()).total_seconds() / 60.0, 0.0)
    frac = min(rem_min / SESSION_MIN, 1.0)
    T_rem = frac / 252.0
    sigma_pts = S * atm_iv * math.sqrt(T_rem) if (atm_iv and T_rem > 0) else None

    def p_above(K):
        if not sigma_pts or not atm_iv:
            return None
        d2 = (math.log(S / K) + (RF - 0.5 * atm_iv ** 2) * T_rem) / (atm_iv * math.sqrt(T_rem))
        return round(ncdf(d2) * 100, 1)

    lvl_hi = 25800 if S > 25600 else round(atm + 100)
    lvl_lo = 25600 if S > 25600 else round(atm - 100)
    p_hi, p_lo_above = p_above(lvl_hi), p_above(lvl_lo)
    p_mid = round(p_lo_above - p_hi, 1) if (p_hi is not None and p_lo_above is not None) else None
    p_lo = round(100 - p_lo_above, 1) if p_lo_above is not None else None

    snap = {
        "collected_ts": fmt(now_ist()),
        "spot_ts": spot_ts,
        "chain_ts": chain_ts,
        "expiry": expiry,
        "spot": S,
        "open": n50.get("open"),
        "high": n50.get("high"),
        "low": n50.get("low"),
        "prev_close": n50.get("previousClose"),
        "pct": round((S - n50["previousClose"]) / n50["previousClose"] * 100, 2)
               if n50.get("previousClose") else None,
        "vix": vix["last"] if vix else None,
        "atm": atm,
        "ce_ltp": ce_ltp,
        "pe_ltp": pe_ltp,
        "ce_bid": ce.get("buyPrice1"),
        "ce_ask": ce.get("sellPrice1"),
        "straddle": straddle,
        "atm_iv": round(atm_iv * 100, 2) if atm_iv else None,
        "ce_delta": cg["delta"] if cg else None,
        "ce_gamma": cg["gamma"] if cg else None,
        "ce_theta": cg["theta"] if cg else None,
        "pe_delta": pg["delta"] if pg else None,
        "pcr": round(pe_oi / ce_oi, 4) if ce_oi else None,
        "max_pain": best,
        "pin": pin,
        "top5_gamma_pct": top5,
        "walls_res": res,
        "walls_sup": sup,
        "rem_min": round(rem_min),
        "sigma_pts": round(sigma_pts) if sigma_pts else None,
        "band": [round(S - sigma_pts), round(S + sigma_pts)] if sigma_pts else None,
        "p_hi": p_hi, "p_mid": p_mid, "p_lo": p_lo,
        "lvl_hi": lvl_hi, "lvl_lo": lvl_lo,
        "strikes": len(rows),
        "near": [],
    }

    # ATM +/- 3 strikes for the scalping strip
    band_strikes = [k for k in strikes if abs(k - atm) <= 150]
    prev = STATE.get("prev")
    for r in rows:
        K = r["strikePrice"]
        if K not in band_strikes:
            continue
        c, p = r.get("CE", {}) or {}, r.get("PE", {}) or {}
        co, po = c.get("openInterest"), p.get("openInterest")
        dce = dpe = None
        if prev:
            pc = prev.get("oi_map", {}).get(K)
            if pc:
                dce = None if co is None or pc[0] is None else co - pc[0]
                dpe = None if po is None or pc[1] is None else po - pc[1]
        snap["near"].append({
            "strike": K, "ce_oi": co, "pe_oi": po,
            "ce_delta": dce, "pe_delta": dpe,
            "ce_ltp": c.get("lastPrice"), "pe_ltp": p.get("lastPrice"),
            "ce_iv": c.get("impliedVolatility"), "pe_iv": p.get("impliedVolatility"),
        })

    snap["oi_map"] = {r["strikePrice"]: ((r.get("CE", {}) or {}).get("openInterest"),
                                         (r.get("PE", {}) or {}).get("openInterest"))
                      for r in rows}

    d_ce = d_pe = None
    if prev:
        tot = 0
        for K, v in snap["oi_map"].items():
            pv = prev.get("oi_map", {}).get(K)
            if pv:
                if v[0] is not None and pv[0] is not None:
                    tot += v[0] - pv[0]
        d_ce = tot
        tot = 0
        for K, v in snap["oi_map"].items():
            pv = prev.get("oi_map", {}).get(K)
            if pv:
                if v[1] is not None and pv[1] is not None:
                    tot += v[1] - pv[1]
        d_pe = tot
    snap["d_ce_oi"], snap["d_pe_oi"] = d_ce, d_pe

    return snap


def enrich(snap, series):
    """Add the 1-minute series view and the plain-language read."""
    spots = [p["spot"] for p in series if p.get("spot")]
    e9, e21 = ema(spots, 9), ema(spots, 21)
    snap["series"] = series[-90:]
    snap["samples"] = len(spots)
    snap["ema9"] = round(e9, 1) if e9 else None
    snap["ema21"] = round(e21, 1) if e21 else None
    snap["rsi"] = rsi(spots) if len(spots) > 15 else None
    snap["sess_mean"] = round(sum(spots) / len(spots), 1) if spots else None
    snap["dev_mean"] = round(snap["spot"] - snap["sess_mean"], 1) if snap["sess_mean"] else None
    if snap.get("high") and snap.get("low") and snap["high"] > snap["low"]:
        snap["range_pos"] = round((snap["spot"] - snap["low"]) / (snap["high"] - snap["low"]) * 100)
    else:
        snap["range_pos"] = None

    # transparent rule-based read - not a forecast, not validated
    reasons, score = [], 0
    if e9 and e21:
        if e9 > e21:
            score += 1
            reasons.append("1-min trend is up (short average above long average)")
        elif e9 < e21:
            score -= 1
            reasons.append("1-min trend is down (short average below long average)")
        else:
            reasons.append("1-min trend is flat")
    else:
        reasons.append("not enough 1-minute samples for a trend read yet")
    if snap.get("dev_mean") is not None:
        if snap["dev_mean"] > 5:
            score += 1
            reasons.append("price is above the session average by %.0f points" % snap["dev_mean"])
        elif snap["dev_mean"] < -5:
            score -= 1
            reasons.append("price is below the session average by %.0f points" % abs(snap["dev_mean"]))
        else:
            reasons.append("price is sitting on the session average")
    if snap.get("d_ce_oi") is not None and snap.get("d_pe_oi") is not None:
        net = snap["d_pe_oi"] - snap["d_ce_oi"]
        if net > 0:
            score += 1
            reasons.append("put positions growing faster than calls - supportive")
        elif net < 0:
            score -= 1
            reasons.append("call positions growing faster than puts - capping")
    bias = "UP LEAN" if score >= 2 else ("DOWN LEAN" if score <= -2 else "NEUTRAL")
    snap["bias"] = bias
    snap["bias_score"] = score
    snap["bias_reasons"] = reasons
    snap["bias_note"] = ("Rule-based read, not a forecast. No hit rate: "
                         "0 signals resolved so far.")
    return snap


def do_refresh():
    with STATE["lock"]:
        try:
            snap = build_snapshot()
            prev = STATE.get("last")
            series = list(STATE["series"])
            series.append({"ts": snap["collected_ts"], "spot": snap["spot"]})
            series = series[-240:]
            snap = enrich(snap, series)
            snap["age_sec"] = 0
            snap["stale"] = False
            snap["error"] = None
            STATE["prev"] = prev
            STATE["last"] = snap
            STATE["series"] = series
            save_snap(snap)
            return snap
        except Exception as e:
            STATE["err"] = "%s: %s" % (type(e).__name__, e)
            last = STATE.get("last")
            if last:
                out = dict(last)
                out["stale"] = True
                out["error"] = STATE["err"]
                try:
                    t = datetime.strptime(last["collected_ts"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=IST)
                    out["age_sec"] = int((now_ist() - t).total_seconds())
                except Exception:
                    out["age_sec"] = None
                return out
            return {"error": STATE["err"], "stale": True}


# ---------------------------------------------------------------- server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send(200, HTML_BYTES, "text/html")
            return
        if path == "/api/snapshot":
            snap = do_refresh()
            self._send(200, json.dumps(snap, default=str))
            return
        if path == "/api/health":
            self._send(200, json.dumps({"ok": True, "last": bool(STATE["last"]),
                                        "error": STATE["err"]}))
            return
        self._send(404, json.dumps({"error": "not found"}))


def main():
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("")
    print("  NIFTY ALADDIN - live terminal")
    print("  ------------------------------------------")
    print("  Local:  http://localhost:%d" % PORT)
    print("  Stop:  Ctrl+C")
    print("")
    print("  First pull may take a few seconds.")
    try:
        do_refresh()
        print("  Warm-up pull: OK")
    except Exception as e:
        print("  Warm-up pull failed:", e)
    print("  Ready.")
    print("")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n  stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
