from Pyro4 import expose

class Solver:
    def __init__(self, workers=None, input_file_name=None, output_file_name=None):
        self.workers = workers
        self.input_file_name = input_file_name
        self.output_file_name = output_file_name
        print("Solver initialized")

    def solve(self):
        print("Job started")
        if not self.workers:
            print("No workers available")
            return

        key, text = self.read_input()
        n = len(text)
        w = len(self.workers)

        if n == 0:
            self.write_output("")
            return

        chunks = self.map_chunks(text, w)
        mapped = []
        kpos = 0
        for i in range(w):
            mapped.append(self.workers[i].mymap(chunks[i], key, kpos))
            kpos = (kpos + len(chunks[i])) % len(key)

        result = self.myreduce(mapped)
        self.write_output(result)
        print("Job finished")

    @staticmethod
    def map_chunks(text, w):
        n = len(text)
        if w <= 0:
            return []
        if w == 1:
            return [text]

        base = n // w
        rem = n % w
        chunks = []
        start = 0
        for i in range(w):
            size = base + (1 if i < rem else 0)
            end = start + size
            chunks.append(text[start:end])
            start = end
        return chunks

    @staticmethod
    @expose
    def mymap(text, key, kpos):
        out = []
        key_len = len(key)
        for ch in text:
            out.append(chr(ord(ch) ^ ord(key[kpos])))
            kpos = (kpos + 1) % key_len
        return ''.join(out)

    @staticmethod
    @expose
    def myreduce(mapped):
        output = []
        for future in mapped:
            # future.value містить результат від воркера
            output.append(future.value)
        return ''.join(output)

    def read_input(self):
        with open(self.input_file_name, 'r') as f:
            key = f.readline().strip()
            text = f.readline().strip()
        return key, text

    def write_output(self, output):
        with open(self.output_file_name, 'w') as f:
            f.write(output + "\n")
        print("Output written to", self.output_file_name)
