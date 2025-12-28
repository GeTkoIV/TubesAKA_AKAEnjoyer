import gradio as gr
import time
import matplotlib.pyplot as plt
import sys
import random
import threading


sys.setrecursionlimit(200000)


try:
    threading.stack_size(128 * 1024 * 1024) 
except RuntimeError:
    print("Warning: Gagal mengubah stack size. Program mungkin tetap crash.")




def bubble_sort_iterative(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

def bubble_sort_recursive(arr, n=None):
    if n is None: n = len(arr)
    if n <= 1: return arr
    for i in range(n - 1):
        if arr[i] > arr[i + 1]:
            arr[i], arr[i + 1] = arr[i + 1], arr[i]
    return bubble_sort_recursive(arr, n - 1)

def insertion_sort_iterative(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr

def insertion_sort_recursive(arr, n=None):
    if n is None: n = len(arr)
    if n <= 1: return arr
    insertion_sort_recursive(arr, n - 1)
    last = arr[n - 1]
    j = n - 2
    while j >= 0 and arr[j] > last:
        arr[j+1] = arr[j]
        j -= 1
    arr[j+1] = last
    return arr


def benchmark_logic(max_n, output_container):
    """
    Fungsi ini akan dijalankan di dalam Thread khusus dengan Stack Besar.
    Hasilnya disimpan di 'output_container' (dictionary).
    """
    try:
        n_limit = int(max_n)
        if n_limit <= 0:
            output_container['result'] = ("Error", "Error", None, "Masukkan angka positif > 0")
            return
        
        if n_limit > 10000:
             print("Warning: N > 10.000 akan memakan waktu SANGAT LAMA karena O(N^2).")

    except ValueError:
        output_container['result'] = ("Error", "Error", None, "Input tidak valid")
        return

    test_sizes = [10, 100, 500, 1000, 2000, 3000, 4000, 5000]
    
    large_steps = [10000, 20000] 
    for s in large_steps:
        if s <= n_limit:
            test_sizes.append(s)
            
    if n_limit not in test_sizes:
        test_sizes.append(n_limit)
        test_sizes.sort()

    test_sizes = [s for s in test_sizes if s <= n_limit]

    results = {
        "Bubble Iter": [], "Bubble Rec": [],
        "Insert Iter": [], "Insert Rec": []
    }

    error_log = ""

    for size in test_sizes:
        sample_data = [random.randint(1, 100000) for _ in range(size)]
        
        data = sample_data.copy()
        start = time.perf_counter()
        bubble_sort_iterative(data)
        results["Bubble Iter"].append(time.perf_counter() - start)

        try:
            data = sample_data.copy()
            start = time.perf_counter()
            bubble_sort_recursive(data)
            results["Bubble Rec"].append(time.perf_counter() - start)
        except RecursionError:
            results["Bubble Rec"].append(None)
            error_log += f"Bubble Rec kena limit Python di N={size}\n"
        except Exception as e:
            results["Bubble Rec"].append(None)
            error_log += f"Bubble Rec Error Lain: {e}\n"

        data = sample_data.copy()
        start = time.perf_counter()
        insertion_sort_iterative(data)
        results["Insert Iter"].append(time.perf_counter() - start)

        try:
            data = sample_data.copy()
            start = time.perf_counter()
            insertion_sort_recursive(data)
            results["Insert Rec"].append(time.perf_counter() - start)
        except RecursionError:
            results["Insert Rec"].append(None)
            error_log += f"Insert Rec kena limit Python di N={size}\n"
        except Exception as e:
            results["Insert Rec"].append(None)
            error_log += f"Insert Rec Error Lain: {e}\n"

    fig, ax = plt.subplots(figsize=(10, 6))
    
    def plot_line(key, label, marker):
        valid_idxs = [i for i, v in enumerate(results[key]) if v is not None]
        x = [test_sizes[i] for i in valid_idxs]
        y = [results[key][i] for i in valid_idxs]
        if x: ax.plot(x, y, label=label, marker=marker)

    plot_line("Bubble Iter", "Bubble (Iteratif)", 'o')
    plot_line("Bubble Rec", "Bubble (Rekursif)", 's')
    plot_line("Insert Iter", "Insertion (Iteratif)", '^')
    plot_line("Insert Rec", "Insertion (Rekursif)", 'd')

    ax.set_title(f'Benchmark Sorting (Max N={n_limit})')
    ax.set_xlabel('Ukuran Masukan (N)')
    ax.set_ylabel('Waktu (detik)')
    ax.legend()
    ax.grid(True)

    analysis_text = (
        f"Analisis (Threading Enabled):\n"
        f"1. Stack Overflow berhasil dicegah menggunakan Thread Stack Size = 128MB.\n"
        f"2. {error_log}"
        f"3. Perhatikan: Meskipun tidak crash, rekursif tetap lebih lambat dari iteratif "
        f"karena overhead pemanggilan fungsi.\n"
    )

    output_container['result'] = ("Selesai", "Selesai", fig, analysis_text)


def run_analysis_wrapper(max_n):
    """
    Fungsi pembungkus ini tugasnya hanya membuat Thread baru,
    menunggu thread selesai, lalu mengembalikan hasilnya ke Gradio.
    """
    output_container = {}
    
    t = threading.Thread(target=benchmark_logic, args=(max_n, output_container))
    
    t.start()
    
    t.join()
    
    return output_container.get('result', ("Error", "Error", None, "Gagal mengambil hasil"))


with gr.Blocks(title="High Stack Sorting") as demo:
    gr.Markdown("# Analisis Sorting (Anti Stack Overflow)")
    gr.Markdown("Menggunakan teknik **Threading** dengan Stack Size 128MB untuk mencegah crash pada rekursi dalam.")
    
    with gr.Row():
        input_size = gr.Number(label="Masukkan N (Saran Max 5000 agar tidak menunggu lama)", value=2500)
        btn = gr.Button("Jalankan Benchmark", variant="primary")
    
    with gr.Row():
        out_status = gr.Textbox(label="Status Bubble")
        out_status_ins = gr.Textbox(label="Status Insertion")
    
    with gr.Row():
        out_plot = gr.Plot(label="Grafik Result")
    
    with gr.Row():
        out_analysis = gr.Textbox(label="Log Analisis", lines=6)

    btn.click(
        fn=run_analysis_wrapper, 
        inputs=input_size, 
        outputs=[out_status, out_status_ins, out_plot, out_analysis]
    )

if __name__ == "__main__":
    demo.launch()