"""Copy the brooch's recordings to this computer over the USB cable (no Wi-Fi, no card reader).

Use:  python fetch_recordings.py            list recordings and copy any new ones into ./recordings
      python fetch_recordings.py --play     the same, then play the newest one
Needs the brooch_web sketch on the board and nothing else: standard-library Python only (macOS/Linux).
"""
import glob, os, subprocess, sys, termios, time

def open_port():
    ports = glob.glob('/dev/cu.usbmodem*') or glob.glob('/dev/ttyACM*')
    if not ports:
        sys.exit('Board not found: is the USB cable plugged in?')
    fd = os.open(ports[0], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    a = termios.tcgetattr(fd)
    a[0] = a[1] = a[3] = 0
    a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
    a[4] = a[5] = termios.B115200
    termios.tcsetattr(fd, termios.TCSANOW, a)
    return fd

buf = b''
def read_some(fd, timeout):
    global buf
    end = time.time() + timeout
    while time.time() < end:
        try:
            d = os.read(fd, 65536)
        except BlockingIOError:
            d = b''
        if d:
            buf += d
            return True
        time.sleep(.005)
    return False

def read_line(fd, timeout=4):
    global buf
    end = time.time() + timeout
    while b'\n' not in buf:
        if time.time() > end or not read_some(fd, .2) and time.time() > end:
            return None
    line, buf = buf.split(b'\n', 1)
    return line.decode(errors='replace').strip()

def main():
    global buf
    fd = open_port()
    time.sleep(.3)
    read_some(fd, .3); buf = b''
    os.write(fd, b'L\n')
    files = []
    while True:
        line = read_line(fd)
        if line is None:
            sys.exit('No answer from the board. Unplug and replug the USB cable, then try again.')
        if line == 'END':
            break
        if line.startswith('FILE '):
            _, name, size = line.split()
            files.append((name, int(size)))
    files.sort()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recordings')
    os.makedirs(out, exist_ok=True)
    if not files:
        print('No recordings on the card yet.')
    for name, size in files:
        secs = max(size - 44, 0) / 32000
        path = os.path.join(out, name)
        if os.path.exists(path) and os.path.getsize(path) == size:
            print(f'{name}  {secs:5.1f} s  (already copied)')
            continue
        os.write(fd, f'G {name}\n'.encode())
        head = read_line(fd)
        while head is not None and not head.startswith(('SIZE', 'ERR')):
            head = read_line(fd)
        if head is None or head.startswith('ERR'):
            print(f'{name}: could not read'); continue
        n = int(head.split()[1])
        while len(buf) < n:
            if not read_some(fd, 5):
                break
        data, buf = buf[:n], buf[n:]
        if len(data) != n:
            print(f'{name}: transfer cut short ({len(data)} of {n} bytes)'); continue
        open(path, 'wb').write(data)
        print(f'{name}  {secs:5.1f} s  copied')
    os.close(fd)
    if '--play' in sys.argv and files:
        newest = os.path.join(out, files[-1][0])
        print('Playing', files[-1][0])
        subprocess.run(['afplay', newest] if sys.platform == 'darwin' else ['aplay', newest])

main()
