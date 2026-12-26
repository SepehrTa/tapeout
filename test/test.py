import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, RisingEdge, ReadOnly

@cocotb.test()
async def test_counter_comprehensive(dut):
    dut._log.info("Start comprehensive counter test")

    # 10 us period (100 kHz) clock
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # 1. Reset & Bidirectional Pin Check
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0b10  # EN = uio_in[1] = 1, LOAD = uio_in[0] = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 3)
    await ReadOnly()  # Counter just reset to 0 on this 3rd rising edge

    assert int(dut.uo_out.value) == 0, f"Reset failed: got {int(dut.uo_out.value)}"
    assert int(dut.uio_oe.value) == 0, f"uio_oe must be 0 (all inputs), got {int(dut.uio_oe.value)}"

    # Release reset on the next rising edge (counter will increment to 1 on the edge AFTER that)
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1

    # 2. Continuous Counting (verify 1 -> 2 -> 3)
    for expected in range(1, 4):
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.uo_out.value) == expected, f"Count mismatch: expected {expected}, got {int(dut.uo_out.value)}"

    # 3. Parallel Load Priority Test
    await RisingEdge(dut.clk)
    dut.ui_in.value = 253
    dut.uio_in.value = 0b11  # Assert load (uio_in[0] = 1), keep EN = 1
    await RisingEdge(dut.clk)
    dut.uio_in.value = 0b10  # De-assert load immediately after clock edge, keep EN = 1
    await ReadOnly()
    assert int(dut.uo_out.value) == 253, f"Load failed: expected 253, got {int(dut.uo_out.value)}"

    # 4. 8-Bit Rollover / Overflow Test (253 -> 254 -> 255 -> 0 -> 1)
    for expected in (254, 255, 0, 1):
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.uo_out.value) == expected, f"Rollover mismatch: expected {expected}, got {int(dut.uo_out.value)}"

    # 5. Hold Test: EN = 0 must freeze the count (count is 1 here)
    await RisingEdge(dut.clk)
    dut.uio_in.value = 0b00  # EN = 0 (takes effect at the next edge; this edge counted to 2)
    await ReadOnly()
    held = int(dut.uo_out.value)
    for _ in range(4):
        await RisingEdge(dut.clk)
        await ReadOnly()
        assert int(dut.uo_out.value) == held, f"Hold failed: expected {held}, got {int(dut.uo_out.value)}"

    # Re-enable: counting must resume from the held value
    await RisingEdge(dut.clk)
    dut.uio_in.value = 0b10  # EN = 1 again
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.uo_out.value) == (held + 1) % 256, f"Resume failed: expected {(held + 1) % 256}, got {int(dut.uo_out.value)}"

    # 6. Reset Priority Over Load (both rst_n=0 and load=1 active simultaneously)
    await RisingEdge(dut.clk)
    dut.ui_in.value = 99
    dut.uio_in.value = 0b11  # load = 1, EN = 1
    dut.rst_n.value = 0   # rst_n = 0 (must win over load)
    await RisingEdge(dut.clk)
    await ReadOnly()
    assert int(dut.uo_out.value) == 0, f"Reset priority failed: expected 0, got {int(dut.uo_out.value)}"

    # Clean up (advance out of ReadOnly phase first)
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    dut.uio_in.value = 0b10  # EN = 1, LOAD = 0
    await RisingEdge(dut.clk)