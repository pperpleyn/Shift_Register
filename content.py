"""
Lesson text and question banks, based on the "Digital Shift Registers - Beginner's Guide".

Question helper:  Q(id, text, correct, wrong1, wrong2, wrong3, why=...)
The correct answer is written FIRST here; app.py shuffles the options before
sending them to the browser, so the position never gives the answer away.
"""


def Q(qid, text, correct, *wrong, why=""):
    assert len(wrong) == 3, qid
    return {"id": qid, "q": text, "correct": correct, "wrong": list(wrong), "why": why}


# --------------------------------------------------------------------------
# LESSON SECTIONS (4 sections x 5 quiz items = 20 lesson quizzes)
# --------------------------------------------------------------------------
SECTIONS = [
    # ------------------------------------------------------------------ 1
    {
        "id": 1,
        "title": "Introduction & Foundational Concepts",
        "summary": "What a shift register is, how flip-flops and the clock work together, and the difference between serial and parallel transfer.",
        "bites": [
            {
                "title": "What is a shift register?",
                "body": """
<p>A <strong>shift register</strong> is a <em>synchronous sequential logic circuit</em> built from a cascade of connected memory cells called <strong>flip-flops</strong>.</p>
<p>Each flip-flop stores exactly <strong>1 bit</strong> of binary information (logic 0 or 1). When a clock signal arrives, the stored bits "shift" to the adjacent flip-flops along the chain.</p>
<div class="callout"><strong>In short:</strong> a chain of 1-bit memories that pass their data along on every clock pulse.</div>""",
            },
            {
                "title": "The relay race analogy",
                "body": """
<p>Imagine a row of <strong>4 runners</strong> standing side by side. Whenever a whistle blows, each runner hands their baton to the teammate on their right.</p>
<table>
<tr><th>In the race</th><th>In the circuit</th></tr>
<tr><td>The whistle</td><td>Clock pulse</td></tr>
<tr><td>A baton</td><td>A data bit</td></tr>
<tr><td>The coach handing a baton to runner 1</td><td>Serial input</td></tr>
<tr><td>The last runner handing theirs off-stage</td><td>Serial output</td></tr>
</table>
<p>Shift registers move binary data through hardware using exactly this step-by-step synchronization.</p>""",
            },
            {
                "title": "Essential building blocks",
                "body": """
<ul>
<li><strong>Flip-flops (D-type):</strong> bistable multivibrators that latch and store a single bit on the <em>rising edge</em> of a clock signal.</li>
<li><strong>Clock signal (Clk):</strong> a common, shared timing pulse that synchronizes all flip-flops at the same time.</li>
</ul>
<div class="callout">Because every flip-flop shares the same clock, all the bits move together, in one step.</div>""",
            },
            {
                "title": "Serial vs. parallel transfer",
                "body": """
<table>
<tr><th>Transfer</th><th>How data moves</th></tr>
<tr><td><strong>Serial</strong></td><td>One bit at a time over a single signal line, across multiple clock cycles.</td></tr>
<tr><td><strong>Parallel</strong></td><td>All bits at once over multiple wires, in a single clock pulse.</td></tr>
</table>
<p>Whether a shift register takes data in (and sends it out) serially or in parallel decides its type. That is the topic of Part 2.</p>""",
            },
        ],
        "quiz": [
            Q("s1q1", "How many bits can one flip-flop store?", "Exactly 1 bit", "2 bits", "4 bits", "8 bits",
              why="Each flip-flop is a 1-bit memory cell."),
            Q("s1q2", "In the relay race analogy, what does the whistle represent?", "The clock pulse", "The serial output", "A data bit", "The reset line",
              why="Every whistle blow makes all runners pass their baton, just like a clock pulse shifts all bits."),
            Q("s1q3", "A shift register is best described as a...", "synchronous sequential logic circuit", "purely combinational circuit", "analog amplifier", "read-only memory",
              why="It has memory (flip-flops) and is driven by a shared clock."),
            Q("s1q4", "Serial transfer moves data...", "one bit at a time over a single line across several clock cycles", "all bits at once in a single clock pulse", "only on the falling edge of reset", "only between two flip-flops",
              why="Serial = one line, one bit per clock cycle."),
            Q("s1q5", "Which signal keeps all flip-flops in a shift register synchronized?", "The shared clock signal", "The serial input", "The parallel load line", "The CLEAR pin",
              why="A common clock pulse reaches every flip-flop at the same time."),
        ],
    },
    # ------------------------------------------------------------------ 2
    {
        "id": 2,
        "title": "The Four Fundamental Operating Modes",
        "summary": "SISO, SIPO, PISO and PIPO: how data enters and exits, what each mode is used for, and the chips behind them.",
        "bites": [
            {
                "title": "Classifying shift registers",
                "body": """
<p>Shift registers are classified by <strong>how data enters</strong> (serial or parallel input) and <strong>how data exits</strong> (serial or parallel output) the array of flip-flops.</p>
<p>That gives four combinations:</p>
<ul>
<li><strong>SISO</strong>: Serial-In, Serial-Out</li>
<li><strong>SIPO</strong>: Serial-In, Parallel-Out</li>
<li><strong>PISO</strong>: Parallel-In, Serial-Out</li>
<li><strong>PIPO</strong>: Parallel-In, Parallel-Out</li>
</ul>""",
            },
            {
                "title": "SISO and SIPO: serial in",
                "body": """
<table>
<tr><th></th><th>SISO</th><th>SIPO</th></tr>
<tr><th>Input</th><td>Serial (1 bit/cycle)</td><td>Serial (1 bit/cycle)</td></tr>
<tr><th>Output</th><td>Serial (1 bit/cycle)</td><td>Parallel (all bits live)</td></tr>
<tr><th>Used for</th><td>Temporary memory buffer, time delay element</td><td>Serial-to-parallel data conversion, display drivers</td></tr>
<tr><th>Common ICs</th><td>74HC595 / 74LS91</td><td>74LS164 / 74LS594</td></tr>
</table>""",
            },
            {
                "title": "PISO and PIPO: parallel in",
                "body": """
<table>
<tr><th></th><th>PISO</th><th>PIPO</th></tr>
<tr><th>Input</th><td>Parallel (simultaneous)</td><td>Parallel (simultaneous)</td></tr>
<tr><th>Output</th><td>Serial (1 bit/cycle)</td><td>Parallel (simultaneous)</td></tr>
<tr><th>Used for</th><td>Parallel-to-serial conversion, sensor bus transmission</td><td>High-speed temporary register storage, CPU data latching</td></tr>
<tr><th>Common ICs</th><td>74HC166 / 74LS165</td><td>74LS198 / 74LS174</td></tr>
</table>""",
            },
            {
                "title": "Quick comparison",
                "body": """
<div class="table-wrap"><table>
<tr><th>Mode</th><th>Input</th><th>Output</th><th>Primary purpose</th></tr>
<tr><td>SISO</td><td>Serial</td><td>Serial</td><td>Buffer / delay</td></tr>
<tr><td>SIPO</td><td>Serial</td><td>Parallel</td><td>Serial to parallel</td></tr>
<tr><td>PISO</td><td>Parallel</td><td>Serial</td><td>Parallel to serial</td></tr>
<tr><td>PIPO</td><td>Parallel</td><td>Parallel</td><td>Fast storage / latching</td></tr>
</table></div>
<div class="callout"><strong>Memory trick:</strong> read the name left to right. The first letter is how data goes <em>in</em>, the last is how it comes <em>out</em>.</div>""",
            },
        ],
        "quiz": [
            Q("s2q1", "Which mode converts serial data into parallel data?", "SIPO", "SISO", "PISO", "PIPO",
              why="Serial-In, Parallel-Out takes bits one at a time and presents them all at once."),
            Q("s2q2", "PISO registers are commonly used for...", "parallel-to-serial conversion, such as sensor bus transmission", "driving seven-segment displays directly", "serial-to-parallel conversion", "analog signal filtering",
              why="PISO loads a whole word at once, then sends it out bit by bit."),
            Q("s2q3", "Which mode has both parallel input and parallel output?", "PIPO", "SISO", "SIPO", "PISO",
              why="Parallel-In, Parallel-Out."),
            Q("s2q4", "A SISO register is typically used as a...", "temporary memory buffer or time delay element", "serial-to-parallel converter", "CPU data latch", "parallel loader",
              why="Bits enter and leave one at a time, so the register simply delays them."),
            Q("s2q5", "What does the output of a SIPO register look like?", "All bits are available live at the same time", "One bit per clock cycle on a single line", "Only the first bit is available", "No output until reset",
              why="Parallel-Out means every stage can be read simultaneously."),
        ],
    },
    # ------------------------------------------------------------------ 3
    {
        "id": 3,
        "title": "Step-by-Step Logic Traces",
        "summary": "Watch bits move through 4-bit registers clock pulse by clock pulse, and see how shifting multiplies or divides by 2.",
        "bites": [
            {
                "title": "Example A: SIPO serial loading",
                "body": """
<p>A 4-bit register starts cleared to <code>0000</code>. A logic <strong>1</strong> is applied to the serial input at Clock Pulse 1, followed by 0s on the next pulses.</p>
<div class="table-wrap"><table>
<tr><th>Clock</th><th>Q<sub>A</sub></th><th>Q<sub>B</sub></th><th>Q<sub>C</sub></th><th>Q<sub>D</sub></th><th>Output</th><th>What happens</th></tr>
<tr><td>0 (Reset)</td><td>0</td><td>0</td><td>0</td><td>0</td><td><code>0000</code></td><td>Cleared with the CLEAR (CLR) pin</td></tr>
<tr><td>Pulse 1</td><td>1</td><td>0</td><td>0</td><td>0</td><td><code>1000</code></td><td>The 1 enters the first stage</td></tr>
<tr><td>Pulse 2</td><td>0</td><td>1</td><td>0</td><td>0</td><td><code>0100</code></td><td>The 1 shifts right to Q<sub>B</sub></td></tr>
<tr><td>Pulse 3</td><td>0</td><td>0</td><td>1</td><td>0</td><td><code>0010</code></td><td>The 1 shifts right to Q<sub>C</sub></td></tr>
<tr><td>Pulse 4</td><td>0</td><td>0</td><td>0</td><td>1</td><td><code>0001</code></td><td>The 1 reaches Q<sub>D</sub>: a full 4-bit word is ready</td></tr>
</table></div>""",
            },
            {
                "title": "Example B: PISO unloading",
                "body": """
<p>The word <code>1010</code> is loaded into the flip-flops <strong>at the same time</strong> using a 2-to-1 multiplexer selection line. Then it shifts out serially.</p>
<div class="table-wrap"><table>
<tr><th>Cycle</th><th>Serial out</th><th>Significance</th><th>Internal operation</th></tr>
<tr><td>Parallel load (pulse 0)</td><td>-</td><td>-</td><td>1010 is written into all flip-flops at once</td></tr>
<tr><td>Pulse 1</td><td><code>1</code></td><td>MSB (most significant)</td><td>Q0 is driven onto the serial line</td></tr>
<tr><td>Pulse 2</td><td><code>0</code></td><td>Bit 2</td><td>Internal right-shift; Q1 goes out</td></tr>
<tr><td>Pulse 3</td><td><code>1</code></td><td>Bit 1</td><td>Internal right-shift; Q2 goes out</td></tr>
<tr><td>Pulse 4</td><td><code>0</code></td><td>LSB (least significant)</td><td>Q3 goes out: transfer complete</td></tr>
</table></div>""",
            },
            {
                "title": "Example C: right-shift arithmetic",
                "body": """
<p>Load the parallel input <code>1101</code> (decimal 13) into a PIPO register and shift right:</p>
<table>
<tr><th>Step</th><th>Register</th><th>Decimal</th><th>Meaning</th></tr>
<tr><td>Loaded</td><td><code>1101</code></td><td>13</td><td>Starting value</td></tr>
<tr><td>Shift right 1</td><td><code>0110</code></td><td>6</td><td>Integer division by 2</td></tr>
<tr><td>Shift right 2</td><td><code>0011</code></td><td>3</td><td>Integer division by 4</td></tr>
</table>""",
            },
            {
                "title": "Key takeaway",
                "body": """
<div class="callout"><strong>Shifting left multiplies a binary value by 2. Shifting right divides it by 2.</strong></div>
<p>Try it: <code>0011</code> is 3. Shift left once and you get <code>0110</code>, which is 6. Shift left again for <code>1100</code>, which is 12.</p>
<p>This is why shift registers are so useful inside arithmetic circuits: multiplying and dividing by powers of two costs only a few clock pulses.</p>""",
            },
        ],
        "quiz": [
            Q("s3q1", "In Example A, what does the register hold after Clock Pulse 2?", "0100", "1000", "0010", "0001",
              why="The 1 has moved one stage right of where it started, into Q_B."),
            Q("s3q2", "In Example A, what is the parallel output after Pulse 4?", "0001", "1000", "1111", "0000",
              why="The single 1 has traveled all the way to Q_D."),
            Q("s3q3", "In Example B, which bit leaves the PISO register first?", "1 (the MSB)", "0 (the LSB)", "The middle bit", "All bits leave together",
              why="The word 1010 shifts out MSB first, so the first bit is 1."),
            Q("s3q4", "Shifting 1101 (13) right by one position gives...", "0110 (6)", "1010 (10)", "0011 (3)", "1110 (14)",
              why="A right shift is an integer division by 2: 13 / 2 = 6."),
            Q("s3q5", "Shifting a binary value left by one position...", "multiplies it by 2", "divides it by 2", "adds 1 to it", "leaves it unchanged",
              why="Each left shift doubles the value."),
        ],
    },
    # ------------------------------------------------------------------ 4
    {
        "id": 4,
        "title": "Advanced Architectures & Real-World Applications",
        "summary": "Universal shift registers, ring and Johnson counters, and where shift registers show up in real engineering work.",
        "bites": [
            {
                "title": "Universal shift register",
                "body": """
<p>A <strong>universal shift register</strong> (for example the <strong>74LS194</strong>) combines multiplexers with N flip-flops, controlled by two mode-select pins, <strong>S0</strong> and <strong>S1</strong>.</p>
<p>It can perform 4 operations:</p>
<ul><li>Parallel load</li><li>Shift left</li><li>Shift right</li><li>Hold (no change)</li></ul>
<p>It is widely used in arithmetic logic units (ALUs) for rapid binary multiplication and division.</p>""",
            },
            {
                "title": "Standard ring counter",
                "body": """
<p>Connect the output Q of the <strong>last</strong> flip-flop straight back to the serial input D of the <strong>first</strong> one, and the shift register becomes a circulating counter.</p>
<p>A single high bit travels around the ring. With <strong>N flip-flops</strong> it produces <strong>N distinct timing states</strong>.</p>
<div class="callout"><strong>Example:</strong> 4 flip-flops, starting at <code>1000</code> &rarr; <code>0100</code> &rarr; <code>0010</code> &rarr; <code>0001</code> &rarr; back to <code>1000</code>.</div>""",
            },
            {
                "title": "Johnson (twisted ring) counter",
                "body": """
<p>In a Johnson counter, the <strong>inverted output</strong> (Q-bar) of the last flip-flop is fed back to the first one's input.</p>
<p>An N-stage Johnson counter produces <strong>2N distinct states</strong>, so it needs <strong>half as many flip-flops</strong> as a standard ring counter for the same sequence length.</p>
<table>
<tr><th>Counter</th><th>Feedback</th><th>States for N flip-flops</th></tr>
<tr><td>Ring</td><td>Q of last stage to D of first</td><td>N</td></tr>
<tr><td>Johnson</td><td>Q-bar of last stage to D of first</td><td>2N</td></tr>
</table>""",
            },
            {
                "title": "Real-world applications",
                "body": """
<div class="table-wrap"><table>
<tr><th>Application</th><th>Type</th><th>How it works</th><th>Trade-off</th></tr>
<tr><td>Long-distance data transmission</td><td>PISO</td><td>Turns multi-wire parallel data into one serial stream for Ethernet/SPI wires.</td><td>Fewer cables and IC pins; less timing skew.</td></tr>
<tr><td>Sensor data acquisition</td><td>PISO</td><td>Reads dozens of sensors at once, then streams them bit by bit into one microcontroller pin.</td><td>Saves microcontroller pins; slight latency as bits unload.</td></tr>
<tr><td>Microprocessor data registers</td><td>PIPO</td><td>Acts as a high-speed latch holding two numbers before an adder/ALU.</td><td>Very high throughput; needs more pins and circuit area.</td></tr>
<tr><td>Hardware clock synchronization</td><td>SISO</td><td>Holds signals for exact clock cycles to align fast and slow peripherals.</td><td>Simple control; adds a predictable delay.</td></tr>
</table></div>""",
            },
        ],
        "quiz": [
            Q("s4q1", "Which set lists the four operations of a universal shift register?", "Parallel load, shift left, shift right, hold", "Add, subtract, multiply, divide", "Set, reset, toggle, clear", "Read, write, erase, verify",
              why="The S0/S1 mode pins select among these four."),
            Q("s4q2", "How is a standard ring counter wired?", "Q of the last stage goes to D of the first stage", "Q-bar of the last stage goes to D of the first stage", "All outputs are tied to the clock", "The serial input is grounded",
              why="The same bit simply circulates around the ring."),
            Q("s4q3", "How many distinct states does a 4-stage Johnson counter produce?", "8", "4", "2", "16",
              why="An N-stage Johnson counter has 2N states: 2 x 4 = 8."),
            Q("s4q4", "Which register type converts multi-wire parallel data into one serial stream for long-distance transmission?", "PISO", "SIPO", "SISO", "PIPO",
              why="Parallel-In, Serial-Out reduces cable cost and pin count."),
            Q("s4q5", "Which application uses a PIPO register as a high-speed latch before an adder or ALU?", "Microprocessor data registers", "Long-distance data transmission", "Sensor data logging", "Display drivers",
              why="PIPO offers extremely high throughput but needs more pins and area."),
        ],
    },
]

# --------------------------------------------------------------------------
# FINAL EXAM BANK (32 items; only 20 are drawn per attempt)
# --------------------------------------------------------------------------
EXAM_BANK = [
    Q("x01", "What happens to the stored bits when a clock pulse arrives at a shift register?", "They shift to the adjacent flip-flops", "They are all erased", "They are inverted", "They are copied to every stage",
      why="Shifting on each clock pulse is what the register is named for."),
    Q("x02", "Which flip-flop type is used as the building block in the guide?", "D-type", "T-type only", "Latch-free SR gate", "Analog comparator",
      why="D-type flip-flops latch the data on the clock's rising edge."),
    Q("x03", "On which clock event does a D-type flip-flop latch its data?", "The rising edge", "Any power-up", "Only when reset is held", "The falling edge of the data line",
      why="The guide describes latching on the rising edge of the clock."),
    Q("x04", "How many flip-flops does a 4-bit shift register contain?", "4", "2", "8", "16",
      why="One flip-flop per stored bit."),
    Q("x05", "In the relay race analogy, who supplies new data to the first runner?", "The coach (serial input)", "The whistle", "The last runner", "The spectators",
      why="The coach represents the serial input."),
    Q("x06", "Parallel transfer sends the bits...", "all at once over several wires in one clock pulse", "one at a time over one wire", "only on every other pulse", "through the CLEAR pin",
      why="Parallel means simultaneous, over multiple wires."),
    Q("x07", "Which operating mode is best for display drivers that need all bits at once?", "SIPO", "SISO", "PISO", "None of them",
      why="SIPO converts serial data into parallel outputs."),
    Q("x08", "Which mode reads many parallel sensor lines and sends them over a single wire?", "PISO", "SIPO", "SISO", "PIPO",
      why="PISO is the parallel-to-serial converter."),
    Q("x09", "Which mode is used for high-speed temporary storage and CPU data latching?", "PIPO", "SISO", "SIPO", "PISO",
      why="Parallel-in and parallel-out makes it fast."),
    Q("x10", "A SISO register can serve as a...", "time delay element", "serial-to-parallel converter", "frequency divider only", "analog-to-digital converter",
      why="Data comes out a fixed number of clock cycles after it goes in."),
    Q("x11", "In a 4-bit SISO register, after how many clock pulses does a bit entering stage 1 appear at the output of stage 4?", "4", "1", "2", "8",
      why="It advances one stage per pulse, so it needs 4 pulses to reach stage 4."),
    Q("x12", "How many clock pulses does it take to fully load a 4-bit word serially into a SIPO register?", "4", "1", "2", "16",
      why="One bit enters per pulse."),
    Q("x13", "How does a PISO register decide between loading data and shifting?", "A 2-to-1 multiplexer selection line", "The size of the clock pulse", "The color of the output", "A second clock input only",
      why="The mux selects parallel-load or shift for each flip-flop input."),
    Q("x14", "Which pin returns a shift register to 0000?", "CLEAR (CLR)", "Serial output", "Clock", "Mode select S0",
      why="The CLEAR pin resets all flip-flops."),
    Q("x15", "A 4-bit register holds 1000 and shifts right once with 0 on the serial input. What does it hold now?", "0100", "0001", "1100", "0000",
      why="The 1 moves one stage to the right."),
    Q("x16", "Shifting 0110 left once gives...", "1100", "0011", "0111", "1001",
      why="6 x 2 = 12, which is 1100."),
    Q("x17", "Shifting 1101 (13) right twice gives...", "0011 (3)", "0110 (6)", "0001 (1)", "1011 (11)",
      why="13 / 4 = 3 (integer division)."),
    Q("x18", "A right shift by one position is equivalent to...", "integer division by 2", "multiplication by 2", "adding 2", "taking the complement",
      why="Each right shift halves the value."),
    Q("x19", "When 1010 is unloaded from a PISO register, which bit is sent last?", "0 (the LSB)", "1 (the MSB)", "The parity bit", "All bits go at once",
      why="The word leaves MSB first and the LSB last."),
    Q("x20", "Which IC is given as an example of a universal shift register?", "74LS194", "74LS91", "74LS165", "74HC595 only",
      why="The 74LS194 supports load, shift left, shift right, and hold."),
    Q("x21", "Which pins control the operation of a universal shift register?", "Mode select pins S0 and S1", "Only the clock", "The serial output", "The power pins",
      why="S0 and S1 pick one of the four operations."),
    Q("x22", "Which of these is NOT an operation of a universal shift register?", "Analog-to-digital conversion", "Parallel load", "Shift left", "Hold",
      why="The four operations are parallel load, shift left, shift right, and hold."),
    Q("x23", "A standard ring counter built from 5 flip-flops produces how many distinct states?", "5", "10", "25", "2",
      why="A ring counter has N states for N flip-flops."),
    Q("x24", "What is fed back to the first flip-flop in a Johnson counter?", "The inverted output of the last flip-flop", "The clock signal", "The output of the second flip-flop", "Nothing; it is left open",
      why="The inverted feedback gives the 'twisted' ring."),
    Q("x25", "How many distinct states does a 5-stage Johnson counter have?", "10", "5", "25", "32",
      why="2N = 10."),
    Q("x26", "What is the advantage of a Johnson counter over a standard ring counter?", "It needs half as many flip-flops for the same sequence length", "It runs without a clock", "It stores analog values", "It has no feedback",
      why="2N states from N flip-flops versus N states."),
    Q("x27", "Why does a PISO register reduce cable cost for long-distance links?", "Many parallel wires become one serial line", "It removes the need for a clock", "It amplifies the signal", "It encrypts the data",
      why="Fewer wires and fewer IC pins."),
    Q("x28", "What is the trade-off of using PISO for sensor data logging?", "Slight latency as bits unload serially", "It needs far more microcontroller pins", "It cannot read more than one sensor", "It loses the first bit",
      why="Serial unloading takes extra clock cycles."),
    Q("x29", "In a microprocessor, what do PIPO registers hold before the ALU?", "Two binary numbers at the same time", "Only the clock", "Analog sensor voltages", "The instruction cache's power supply",
      why="They act as a fast latch feeding the adder/ALU."),
    Q("x30", "Which register type helps align timing between fast and slow peripherals?", "SISO", "PIPO", "PISO", "Universal only",
      why="A SISO register holds data for exact clock cycles."),
    Q("x31", "What does a standard ring counter normally contain when it runs?", "A single high bit circulating", "All bits set to 1", "A random pattern", "An alternating 0101 pattern only",
      why="One high bit moving around the ring marks each timing state."),
    Q("x32", "What is the main drawback of PIPO registers?", "They need more pins and circuit area", "They are slow", "They cannot hold data", "They only work with serial data",
      why="Parallel connections cost pins and area, in exchange for speed."),
]

assert len(EXAM_BANK) > 20
for _s in SECTIONS:
    assert len(_s["quiz"]) == 5
