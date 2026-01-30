import keyboard
import time
import threading

MORSE_DICT = {
    (0, 1): "A", (1, 0, 0, 0): "B", (1, 0, 1, 0): "C", (1, 0, 0): "D", (0,): "E",
    (0, 0, 1, 0): "F", (1, 1, 0): "G", (0, 0, 0, 0): "H", (0, 0): "I", (0, 1, 1, 1): "J",
    (1, 0, 1): "K", (0, 1, 0, 0): "L", (1, 1): "M", (1, 0): "N", (1, 1, 1): "O",
    (0, 1, 1, 0): "P", (1, 1, 0, 1): "Q", (0, 1, 0): "R", (0, 0, 0): "S", (1,): "T",
    (0, 0, 1): "U", (0, 0, 0, 1): "V", (0, 1, 1): "W", (1, 0, 0, 1): "X", (1, 0, 1, 1): "Y",
    (1, 1, 0, 0): "Z"
}

press_time = 0
curr_letter_signals = []
current_word = ""
curr_sentence = ""
letter_timer = None
word_timer = None
space_is_down = False
data_lock = threading.Lock()

def finish_letter():
    global current_word, word_timer
    
    with data_lock:
        if not curr_letter_signals:
            return

        key = tuple(curr_letter_signals)
        letter = MORSE_DICT.get(key, "?")
        
        print(f"\rHarf Tamamlandı: {letter} {curr_letter_signals}")
        current_word += letter
        curr_letter_signals.clear()

    if word_timer:
        word_timer.cancel()
    word_timer = threading.Timer(3.0, finish_word)
    word_timer.start()

def finish_word():
    global current_word, curr_sentence
    with data_lock:
        if current_word:
            print(f"\n--- Kelime Tamamlandı: {current_word} ---\n")
            curr_sentence += current_word + " "
            current_word = ""
            

def on_space_down(e):
    global press_time, space_is_down, letter_timer, word_timer

    if space_is_down:
        return

    space_is_down = True
    press_time = time.time()

    if letter_timer:
        letter_timer.cancel()
    if word_timer:
        word_timer.cancel()

def on_space_up(e):
    global press_time, space_is_down, letter_timer

    if not space_is_down:
        return

    space_is_down = False
    duration = time.time() - press_time
    
    with data_lock:
        if duration < 0.3:
            curr_letter_signals.append(0)
            signal_type = "."
        else:
            curr_letter_signals.append(1)
            signal_type = "-"
    
    print(f"{signal_type} ({duration:.2f}s)", end=" ", flush=True)

    letter_timer = threading.Timer(1.0, finish_letter)
    letter_timer.start()

keyboard.on_press_key("space", on_space_down)
keyboard.on_release_key("space", on_space_up)

def print_status():
    print(f"\n[DURUM] Mevcut Cümle: {curr_sentence}") 
keyboard.on_press_key("p", lambda _: print_status())

print("Mors Alfabesi Çözücü Başlatıldı...")
print("- Nokta için kısa basın (<0.3s)")
print("- Çizgi için uzun basın (>0.3s)")
print("- Çıkmak için ESC tuşuna basın.\n")

keyboard.wait("esc")
