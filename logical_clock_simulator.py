from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from itertools import combinations
from queue import Queue
from threading import Barrier, Lock

Vector = tuple[int, int, int]


@dataclass(frozen=True)
class Message:
    name: str
    sender: int
    lamport: int
    vector: Vector


@dataclass(frozen=True)
class Write:
    pid: int
    key: str
    value: str
    vector: Vector


def happens_before(left: Vector, right: Vector) -> bool:
    return left != right and all(a <= b for a, b in zip(left, right))


class Process:
    def __init__(self, pid, mailboxes, log_lock):
        self.pid = pid
        self.mailboxes = mailboxes
        self.log_lock = log_lock
        self.lamport_clock = 0
        self.vector_clock = (0, 0, 0)
        self.writes = []

    def log(self, event):
        with self.log_lock:
            print(f"P{self.pid} {event} | L={self.lamport_clock} V={self.vector_clock}")

    def advance(self, received=None):
        if received is not None:
            self.lamport_clock = max(self.lamport_clock, received.lamport)
            self.vector_clock = tuple(
                max(local, remote)
                for local, remote in zip(self.vector_clock, received.vector)
            )
        self.lamport_clock += 1
        vector = list(self.vector_clock)
        vector[self.pid] += 1
        self.vector_clock = tuple(vector)

    def local_event(self, key, value):
        self.advance()
        self.writes.append(Write(self.pid, key, value, self.vector_clock))
        self.log(f"LOCAL write {key}={value}")

    def send_message(self, name, target):
        self.advance()
        message = Message(name, self.pid, self.lamport_clock, self.vector_clock)
        self.log(f"SEND {name} to P{target}")
        self.mailboxes[target].put(message)

    def receive_message(self):
        message = self.mailboxes[self.pid].get(timeout=5)
        previous = f"L={self.lamport_clock} V={self.vector_clock}"
        self.advance(message)
        self.log(f"RECV {message.name} from P{message.sender} (before {previous})")


def run_p0(process):
    process.local_event("x", "A")
    process.send_message("m01", 1)
    process.receive_message()


def run_p1(process):
    process.local_event("x", "B")
    process.receive_message()
    process.local_event("x", "C")
    process.send_message("m12", 2)


def run_p2(process):
    process.receive_message()
    process.send_message("m20", 0)


def run_process(start, scenario, process):
    start.wait()
    scenario(process)


def main():
    mailboxes = [Queue() for _ in range(3)]
    log_lock = Lock()
    start = Barrier(3)
    processes = [Process(pid, mailboxes, log_lock) for pid in range(3)]
    print("Logical Clock Simulator | P0, P1, P2")
    print("L = Lamport clock; V = vector clock (P0, P1, P2)\n")
    with ThreadPoolExecutor(max_workers=3) as executor:
        workers = [
            executor.submit(run_process, start, scenario, process)
            for scenario, process in zip((run_p0, run_p1, run_p2), processes)
        ]
        for worker in workers:
            worker.result()

    print("\nWrite comparison for x")
    writes = [write for process in processes for write in process.writes]
    for left, right in combinations(writes, 2):
        if left.key != right.key:
            continue
        if happens_before(left.vector, right.vector):
            relation = "-> (causal)"
        elif happens_before(right.vector, left.vector):
            relation = "<- (causal)"
        else:
            relation = "|| (CONFLICT)"
        print(f"P{left.pid}:{left.value} {left.vector} {relation} P{right.pid}:{right.value} {right.vector}")


if __name__ == "__main__":
    main()
