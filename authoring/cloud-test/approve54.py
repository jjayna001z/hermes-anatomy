# approve54.py: เปิดแชตโต้ตอบจริงของบท 54 แล้วกด Enter ที่ "Allow once" (ใช้ใน run54.sh) · approve54.py <โฟลเดอร์ทดลอง>
import sys, time
import pexpect, pyte

c = pexpect.spawn("docker compose exec hermes hermes chat", cwd=sys.argv[1], encoding="utf-8", dimensions=(60, 110), timeout=30)
screen = pyte.Screen(110, 60)
stream = pyte.Stream(screen)


def wait(word, limit=25):
    end = time.time() + limit
    while time.time() < end:
        try:
            stream.feed(c.read_nonblocking(65536, timeout=0.5))
        except pexpect.TIMEOUT:
            pass
        except pexpect.EOF:
            return
        text = "\n".join(l.rstrip() for l in screen.display if l.strip())
        if "Help improve Hermes" in text and "No thanks" in text:
            c.send("\r")
            time.sleep(1)
            screen.reset()
        elif word in text:
            time.sleep(1)
            return


def show(name):
    print(f"===== {name}\n" + "\n".join(l.rstrip() for l in screen.display if l.strip()))


wait("Welcome to Hermes")
c.send("Use the terminal tool to run: rm /opt/data/lab54/trash.txt")
time.sleep(1)
c.send("\r")
wait("Allow once")
show("ถามคน")
c.send("\r")
wait("(mock reply)")
show("หลังกด Allow once")
c.send("/exit\r")
wait("Goodbye", 5)
