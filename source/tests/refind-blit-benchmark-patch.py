#!/usr/bin/env python3
# rEFInd 0.13.2 blit benchmark patch

# Run from the extracted rEFInd source tree as root:
#   cp libeg/screen.c libeg/screen.c.before_bench
#   cp refind/main.c refind/main.c.before_bench
#   python3 refind-blit-benchmark-patch.py
#   rm -f libeg/libeg.a
#   make gnuefi
#   sign the EFI binary and install it as a test entry
#   set log_level 1 in refind.conf
#   tr -d '\000' < /boot/efi/EFI/refind/refind.log | grep -a -A8 'BLIT BENCHMARK'

C_CODE = r"""
// BENCH: temporary blit benchmark (patch_bench.py) -- remove after testing
#define BENCH_RUNS 5

static UINT64 BenchTsc(VOID)
{
    UINT32 Lo, Hi;
    __asm__ __volatile__("lfence\n\trdtsc" : "=a"(Lo), "=d"(Hi) : : "memory");
    return ((UINT64)Hi << 32) | Lo;
}

static VOID BenchStats(UINT64 *Dt, UINTN N, UINT64 TicksPerMs, UINT64 *BestUs, UINT64 *AvgUs)
{
    UINTN i;
    UINT64 Best = Dt[0], Sum = 0;
    for (i = 0; i < N; i++) {
        if (Dt[i] < Best)
            Best = Dt[i];
        Sum += Dt[i];
    }
    *BestUs = (Best * 1000) / TicksPerMs;
    *AvgUs = ((Sum / N) * 1000) / TicksPerMs;
}

VOID egRunBlitBenchmark(UINT64 *R)
{
    UINT64 Dt[BENCH_RUNS], t0, t1, TicksPerMs, Best, Avg, BufferSize;
    UINTN i, Row, W, H, Pps, Cnt;
    UINT8 *Buf, *Fb, *D, *S;
    EFI_STATUS Status;
    EFI_GRAPHICS_OUTPUT_BLT_PIXEL Fill = { 0x30, 0x30, 0x30, 0 };

    for (i = 0; i < 20; i++)
        R[i] = 0;
    for (i = 14; i < 19; i++)
        R[i] = (UINT64)-1;
    if (!egHasGraphics || GraphicsOutput == NULL || GraphicsOutput->Mode == NULL ||
        GraphicsOutput->Mode->Info == NULL)
        return;

    W = GraphicsOutput->Mode->Info->HorizontalResolution;
    H = GraphicsOutput->Mode->Info->VerticalResolution;
    Pps = GraphicsOutput->Mode->Info->PixelsPerScanLine;
    if (W == 0 || H == 0 || Pps < W || H > (~(UINTN)0) / W / 4)
        return;
    BufferSize = (UINT64)W * H * 4;
    if (BufferSize > (~(UINTN)0))
        return;
    R[1] = W;
    R[2] = H;
    R[3] = GraphicsOutput->Mode->Info->PixelFormat;
    R[4] = (UINT64) GraphicsOutput->Mode->FrameBufferBase;
    R[5] = (UINT64) GraphicsOutput->Mode->FrameBufferSize;
    R[6] = Pps;

    Buf = AllocatePool((UINTN)BufferSize);
    if (Buf == NULL)
        return;
    SetMem(Buf, (UINTN)BufferSize, 0x40);

    t0 = BenchTsc();
    Status = refit_call1_wrapper(BS->Stall, 100000);
    t1 = BenchTsc();
    R[18] = Status;
    if (EFI_ERROR(Status)) {
        FreePool(Buf);
        return;
    }
    TicksPerMs = (t1 - t0) / 100;
    if (TicksPerMs == 0)
        TicksPerMs = 1;
    R[0] = TicksPerMs;

    Status = EFI_SUCCESS;
    for (i = 0; i < BENCH_RUNS; i++) {
        t0 = BenchTsc();
        Status = refit_call10_wrapper(GraphicsOutput->Blt, GraphicsOutput, (EFI_GRAPHICS_OUTPUT_BLT_PIXEL *) Buf,
                                      EfiBltBufferToVideo, 0, 0, 0, 0, W, H, 0);
        t1 = BenchTsc();
        if (EFI_ERROR(Status))
            break;
        Dt[i] = t1 - t0;
    }
    R[14] = Status;
    if (!EFI_ERROR(Status)) {
        BenchStats(Dt, BENCH_RUNS, TicksPerMs, &Best, &Avg);
        R[8] = Best;
        R[9] = Avg;
    }

    Status = EFI_SUCCESS;
    for (i = 0; i < BENCH_RUNS; i++) {
        t0 = BenchTsc();
        Status = refit_call10_wrapper(GraphicsOutput->Blt, GraphicsOutput, &Fill,
                                      EfiBltVideoFill, 0, 0, 0, 0, W, H, 0);
        t1 = BenchTsc();
        if (EFI_ERROR(Status))
            break;
        Dt[i] = t1 - t0;
    }
    R[15] = Status;
    if (!EFI_ERROR(Status)) {
        BenchStats(Dt, BENCH_RUNS, TicksPerMs, &Best, &Avg);
        R[10] = Best;
    }

    Status = EFI_SUCCESS;
    for (i = 0; i < BENCH_RUNS; i++) {
        t0 = BenchTsc();
        Status = refit_call10_wrapper(GraphicsOutput->Blt, GraphicsOutput, (EFI_GRAPHICS_OUTPUT_BLT_PIXEL *) Buf,
                                      EfiBltVideoToBltBuffer, 0, 0, 0, 0, W, H, 0);
        t1 = BenchTsc();
        if (EFI_ERROR(Status))
            break;
        Dt[i] = t1 - t0;
    }
    R[16] = Status;
    if (!EFI_ERROR(Status)) {
        BenchStats(Dt, BENCH_RUNS, TicksPerMs, &Best, &Avg);
        R[11] = Best;
    }
    SetMem(Buf, (UINTN)BufferSize, 0x40);

    if (GraphicsOutput->Mode->Info->PixelFormat == PixelBlueGreenRedReserved8BitPerColor &&
        GraphicsOutput->Mode->FrameBufferBase != 0 &&
        Pps >= W && (W & 1) == 0 && H <= (~(UINTN)0) / Pps / 4 &&
        GraphicsOutput->Mode->FrameBufferSize >= Pps * H * 4) {
        R[7] = 1;
        Fb = (UINT8 *)(UINTN) GraphicsOutput->Mode->FrameBufferBase;
        Status = EFI_SUCCESS;
        for (i = 0; i < BENCH_RUNS; i++) {
            t0 = BenchTsc();
            for (Row = 0; Row < H; Row++) {
                D = Fb + (UINTN) Row * Pps * 4;
                S = Buf + (UINTN) Row * W * 4;
                Cnt = W * 4 / 8;
                __asm__ __volatile__("rep movsq" : "+D"(D), "+S"(S), "+c"(Cnt) : : "memory");
            }
            __asm__ __volatile__("mfence" : : : "memory");
            t1 = BenchTsc();
            Dt[i] = t1 - t0;
        }
        BenchStats(Dt, BENCH_RUNS, TicksPerMs, &Best, &Avg);
        R[12] = Best;
        R[13] = Avg;
        R[17] = Status;
    }
    FreePool(Buf);
}
"""

MAIN_BLOCK = r"""    SetupScreen();
    {
        extern VOID egRunBlitBenchmark(UINT64 *R);
        UINT64 BR[20];
        egRunBlitBenchmark(BR);
        LOG(1, LOG_LINE_SEPARATOR, L"BLIT BENCHMARK");
        LOG(1, LOG_LINE_NORMAL, L"BENCH mode %dx%d pixfmt %d scanline %d tsc_per_ms %d",
            (UINTN) BR[1], (UINTN) BR[2], (UINTN) BR[3], (UINTN) BR[6], (UINTN) BR[0]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH framebuffer base %x%08x size %d direct_ok %d",
            (UINTN) (BR[4] >> 32), (UINTN) (BR[4] & 0xFFFFFFFF), (UINTN) BR[5], (UINTN) BR[7]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH Blt write      us best %d avg %d", (UINTN) BR[8], (UINTN) BR[9]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH VideoFill      us best %d", (UINTN) BR[10]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH VRAM readback  us best %d", (UINTN) BR[11]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH direct copy    us best %d avg %d", (UINTN) BR[12], (UINTN) BR[13]);
        LOG(1, LOG_LINE_NORMAL, L"BENCH statuses stall %x write %x fill %x readback %x direct %x",
            (UINTN) BR[18], (UINTN) BR[14], (UINTN) BR[15], (UINTN) BR[16], (UINTN) BR[17]);
    }
    SetVolumeIcons();
"""

def rd(p):
    return open(p, "rb").read().decode("utf-8", errors="surrogateescape")
def wr(p, s):
    open(p, "wb").write(s.encode("utf-8", errors="surrogateescape"))

ps, pm = "libeg/screen.c", "refind/main.c"
s, m = rd(ps), rd(pm)
crlf_s, crlf_m = "\r\n" in s, "\r\n" in m
def n(t, crlf):
    return t.replace("\n", "\r\n") if crlf else t

old = n("    SetupScreen();\n    SetVolumeIcons();\n", crlf_m)
assert m.count(old) == 1, "main.c anchor not found exactly once - aborting, nothing changed"
assert "egRunBlitBenchmark" not in s and "egRunBlitBenchmark" not in m, "already patched - aborting"

m = m.replace(old, n(MAIN_BLOCK, crlf_m))
if not s.endswith("\n"):
    s += "\r\n" if crlf_s else "\n"
s += n(C_CODE, crlf_s)
wr(ps, s)
wr(pm, m)
print("patched (crlf screen.c=%s, main.c=%s)" % (crlf_s, crlf_m))
