import tkinter as tk
from constants import *
from timer_manager import TimerManager
from storage import *
import tkinter.ttk as ttk
from tkinter import messagebox
from timer import Timer
from datetime import datetime

class WeckerUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.config(bg=COLORS["bg"])

        self.timer_manager = TimerManager()
        self.timer_widgets = []
        self.update_counter = 0

        self.load_settings()

        self.setup_tabs()
        self.setup_aktiv_tab()
        self.setup_historie_tab()
        self.setup_statistik_tab()
        self.setup_einstellungen_tab()
        self.load_saved_timers()
        self.check_timer_loop()

    def run(self):
        self.root.mainloop()

    def setup_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.tab_aktiv = tk.Frame(self.notebook, bg=COLORS['bg'])
        self.tab_historie = tk.Frame(self.notebook, bg=COLORS['bg']) 
        self.tab_statistik = tk.Frame(self.notebook, bg=COLORS['bg'])
        self.tab_einstellungen = tk.Frame(self.notebook, bg=COLORS['bg'])
        self.notebook.add(self.tab_aktiv, text="Aktive Timer")
        self.notebook.add(self.tab_historie, text="Historie")
        self.notebook.add(self.tab_statistik, text="Statistik")
        self.notebook.add(self.tab_einstellungen, text="Einstellungen")
        self.notebook.pack(fill='both', expand=True)

    def load_saved_timers(self):

        try:
            geladene_timer_liste = load_timers(JSON_FILENAME)

            for timer in geladene_timer_liste:
                if timer.target_time is not None and timer.target_time < datetime.now():
                    if timer.recurring_type == "Einmalig":
                        self.timer_manager.completed_timers.append(timer)
                        continue
                    else:
                        while timer.target_time <= datetime.now():
                            timer.calculate_next_occurrence()
                    
                    timer.on_complete = lambda t=timer: self.show_notification(t.message, t.kategorie)
                    self.timer_manager.add_timer(timer)

                else:
                    timer.on_complete = lambda t=timer: self.show_notification(t.message, t.kategorie)
                    self.timer_manager.add_timer(timer)

        except Exception as e:
            messagebox.showwarning("Warnung", f"Timer konnten nicht vollständig geladen werden")

    def check_timer_loop(self):
        self.timer_manager.check_all_timers()
        self.update_timer_list()
        self.update_historie_list()

        # Statistiken nur alle 5 Sekunden aktualisieren
        self.update_counter += 1
        if self.update_counter >= 5:
            self.update_statistik()
            self.update_counter = 0

        self.root.after(1000, self.check_timer_loop)

    def setup_aktiv_tab(self):
        self.input_frame = tk.Frame(self.tab_aktiv, bg=COLORS['bg'])
        self.input_frame.pack(side='left', fill='both', padx=20, pady=20)
        self.timer_list_frame = tk.Frame(self.tab_aktiv, bg=COLORS['bg'])
        self.timer_list_frame.pack(side='right', fill='both', expand=True, padx=20, pady=20)
        self.create_input_widgets()
        self.setup_filter_bar()
        self.setup_timer_list_container()

    def create_input_widgets(self):
        # Neuer Timer Label
        self.new_timer_label = tk.Label(self.input_frame,
                                        text="Neuer Timer",
                                        font=("Segoe UI", FONT_SIZES['title'], "bold"),
                                        fg=COLORS['accent'],
                                        bg=COLORS['bg'])
        
        self.new_timer_label.pack(pady=(0, 20))

        # Minuten
        self.minuten_label = tk.Label(self.input_frame,
                                      text="Minuten:",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])
        self.minuten_label.pack(anchor='w', pady=(10, 5))

        self.minuten_entry = tk.Entry(self.input_frame,
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      width=20)
        self.minuten_entry.pack(pady=(0, 10))

        # Uhrzeit
        self.uhrzeit_label = tk.Label(self.input_frame,
                                      text="Uhrzeit[HH:MM]:",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])
        self.uhrzeit_label.pack(anchor='w', pady=(10, 5))

        self.uhrzeit_entry = tk.Entry(self.input_frame,
                                     font=("Segoe UI", FONT_SIZES['normal']),
                                     width=20)
        self.uhrzeit_entry.pack(pady=(0, 10))

        # Nachricht
        self.nachricht_label = tk.Label(self.input_frame,
                                        text="Nachricht(optional):",
                                        font=("Segoe UI", FONT_SIZES['normal']),
                                        fg=COLORS['fg'],
                                        bg=COLORS['bg'])
        self.nachricht_label.pack(anchor='w', pady=(10, 5))

        self.nachricht_entry = tk.Entry(self.input_frame,
                                        font=("Segoe UI", FONT_SIZES['normal']),
                                        width=20)
        self.nachricht_entry.pack(pady=(0, 10))

        # Kategorie
        self.kategorie_label = tk.Label(self.input_frame,
                                        text="Kategorie:",
                                        font=("Segoe UI", FONT_SIZES['normal']),
                                        fg=COLORS['fg'],
                                        bg=COLORS['bg'])
        self.kategorie_label.pack(anchor='w', pady=(10, 5))

        self.kategorie_combo = ttk.Combobox(self.input_frame, values=list(KATEGORIEN.keys()), state='readonly', width=18)
        self.kategorie_combo.set(self.default_kategorie)
        self.kategorie_combo.pack(pady=(0,10))

        # Wochentag-Wiederholung
        self.wiederholungs_label = tk.Label(self.input_frame,
                                            text="Wiederholung:",
                                            font=("Segoe UI", FONT_SIZES['normal']),
                                            fg=COLORS['fg'],
                                            bg=COLORS['bg'])
        self.wiederholungs_label.pack(anchor='w', pady=(10, 5))

        self.wiederholungs_combo = ttk.Combobox(self.input_frame, values=RECURRING_TYPES, state='readonly', width=18)
        self.wiederholungs_combo.set("Einmalig")
        self.wiederholungs_combo.bind("<<ComboboxSelected>>", lambda e: self.toggle_recurring_widgets())
        self.wiederholungs_combo.pack(pady=(0, 10))

        # Wochentag Checkboxen
        self.weekday_vars = []
        self.weekday_frame = tk.Frame(self.input_frame, bg=COLORS['bg'])

        for tag in WEEKDAYS:
            var = tk.IntVar()
            self.weekday_vars.append(var)
            check = tk.Checkbutton(
                self.weekday_frame,
                text=tag[:2],
                variable=var,
                font=("Segoe UI", FONT_SIZES['normal']),
                fg=COLORS['fg'],
                bg=COLORS['bg'],
                selectcolor=COLORS['bg']
            )
            check.pack(side='left', padx=2)

        # Monatliche Optionen
        self.monthly_frame = tk.Frame(self.input_frame, bg=COLORS['bg'])

        self.monthly_day_label = tk.Label(self.monthly_frame,
                                      text="Tag im Monat:",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])

        self.monthly_day_entry = tk.Entry(self.monthly_frame, bg=COLORS['bg'], fg=COLORS['fg'], font=("Segoe UI", FONT_SIZES['normal']), width=5)

        self.position_label = tk.Label(self.monthly_frame,
                                       text="Position",
                                       font=("Segoe UI", FONT_SIZES['normal']),
                                       fg=COLORS['fg'],
                                       bg=COLORS['bg'])

        self.monthly_weekday_type_combo = ttk.Combobox(self.monthly_frame, values=['erster', 'zweiter', 'dritter', 'vierter', 'letzter'], state='readonly', width=18)
        self.monthly_weekday_type_combo.set('erster')

        self.weekday_label = tk.Label(self.monthly_frame,
                                      text="Wochentag:",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])

        self.monthly_weekday_combo = ttk.Combobox(self.monthly_frame,values=WEEKDAYS, state='readonly', width=18)
        self.monthly_weekday_combo.set('Montag')

        # Timer hinzufügen Button
        self.add_timer_button = tk.Button(self.input_frame,
                                          text="Timer hinzufügen",
                                          command=self.add_timer,
                                          font=("Segoe UI", FONT_SIZES['large'], 'bold'),
                                          bg=COLORS['button'],
                                          fg='white',
                                          width=20)
        self.add_timer_button.pack(pady=(20,0))

        self.toggle_recurring_widgets()

    def toggle_recurring_widgets(self):
        recurring_type = self.wiederholungs_combo.get()

        self.weekday_frame.pack_forget()
        self.monthly_frame.pack_forget()

        if recurring_type == "Wöchentlich":
            self.weekday_frame.pack(pady=(10, 10))

        elif recurring_type == "Monatlich (fixer Tag)":
            self.monthly_frame.pack(pady=(10, 10))
            self.monthly_day_label.pack(anchor='w', pady=5)
            self.monthly_day_entry.pack(pady=5)

        elif recurring_type == "Monatlich (Wochentag)":
            self.monthly_frame.pack(pady=(10, 10))
            self.position_label.pack(anchor="w", pady=5)
            self.monthly_weekday_type_combo.pack(pady=5)
            self.weekday_label.pack(anchor="w", pady=5)
            self.monthly_weekday_combo.pack(pady=5)

    def add_timer(self):
        minuten_text = self.minuten_entry.get().strip()
        uhrzeit_text = self.uhrzeit_entry.get().strip()
        nachricht_text = self.nachricht_entry.get().strip()
        kategorie = self.kategorie_combo.get()
        recurring_type = self.wiederholungs_combo.get()

        if not minuten_text and not uhrzeit_text:
            messagebox.showerror("FEHLER", "Bitte Minuten ODER Uhrzeit angeben!")
            return
        
        if minuten_text and uhrzeit_text:
            messagebox.showerror("FEHLER", "Bitte NUR Minuten ODER Uhrzeit angeben!")
            return

        if uhrzeit_text:
            if ":" not in uhrzeit_text:
                messagebox.showerror("FEHLER", "Uhrzeit muss im Format HH:MM sein!")
                return
            
            teile = uhrzeit_text.split(":")
            if len(teile) != 2:
                messagebox.showerror("FEHLER", "Uhrzeit muss im Format HH:MM sein!")
                return
            
            try:
                stunden = int(teile[0])
                minuten = int(teile[1])

                if stunden < 0 or stunden > 23:
                    messagebox.showerror("FEHLER", "Stunden müssen zwischen 0 und 23 sein!")
                    return
                
                if minuten < 0 or minuten > 59:
                    messagebox.showerror("FEHLER", "Minuten müssen zwischen 0 und 59 sein!")
                    return
                
            except ValueError:
                messagebox.showerror("FEHLER", "Ungültige Uhrzeit!")
                return
            

        # Wöchentliche validierung
        if recurring_type == "Wöchentlich":
            mindestens_einer = False
            for var in self.weekday_vars:
                if var.get() == 1:
                    mindestens_einer = True
                    break

            if not mindestens_einer:
                messagebox.showerror("FEHLER", "Bei wöchentlicher Wiederholung muss mindestens ein Wochentag ausgewählt werden!")
                return
            
        # Monatlich (fixer Tag) validierung
        if recurring_type == "Monatlich (fixer Tag)":
            tag_text = self.monthly_day_entry.get().strip()

            if not tag_text:
                messagebox.showerror("FEHLER", "Bitte Tag im Monat angeben")
                return
            
            try:
                tag = int(tag_text)
                if tag < 1 or tag > 31:
                    messagebox.showerror("FEHLER", "Tag muss zwischen 1 und 31 sein!")
                    return
            
            except ValueError:
                messagebox.showerror("FEHLER", "Tag muss eine Zahl sein!")
                return
            
        # Nachricht festlegen
        if not nachricht_text:
            nachricht_text = "Timer"

        # Timer erstellen
        timer = Timer(
            message=nachricht_text,
            kategorie=kategorie,
            on_complete=lambda m=nachricht_text, k=kategorie: self.show_notification(m, k),
            recurring_type=recurring_type
        )

        # Zeit setzen
        if minuten_text:
            try:
                minuten = int(minuten_text)
                timer.set_timer_minutes(minuten)
            except ValueError:
                messagebox.showerror("FEHLER", "Minuten müssen eine Zahl sein!")
                return
        
        else:
            timer.set_timer_time(uhrzeit_text)

        # Recurring Daten setzen
        if recurring_type == "Wöchentlich":
            selected_weekdays = []
            for i, var in enumerate(self.weekday_vars):
                if var.get() == 1:
                    selected_weekdays.append(WEEKDAYS[i])
            timer.selected_weekdays = selected_weekdays

        elif recurring_type == "Monatlich (fixer Tag)":
            timer.monthly_day = int(self.monthly_day_entry.get())

        elif recurring_type == "Monatlich (Wochentag)":
            timer.monthly_weekday_type = self.monthly_weekday_type_combo.get()
            timer.monthly_weekday_name = self.monthly_weekday_combo.get()

        # Timer zum Manager hinzufügen
        self.timer_manager.add_timer(timer)

        # Eingabefelder leeren
        self.minuten_entry.delete(0, tk.END)
        self.uhrzeit_entry.delete(0, tk.END)
        self.nachricht_entry.delete(0, tk.END)
        self.kategorie_combo.set(self.default_kategorie)
        self.wiederholungs_combo.set("Einmalig")
        self.toggle_recurring_widgets()

        # Wochentags-Checkboxen zurücksetzen
        for var in self.weekday_vars:
            var.set(0)

        # Monatliche Felder leeren
        self.monthly_day_entry.delete(0, tk.END)
        self.monthly_weekday_type_combo.set("erster")
        self.monthly_weekday_combo.set("Montag")

        # Erfolgsmeldung!
        messagebox.showinfo("ERFOLG", f"Timer {nachricht_text} wurde hinzugefügt!")

    def setup_timer_list_container(self):
        self.canvas = tk.Canvas(self.timer_list_frame, bg=COLORS['bg'])
        self.scrollbar = tk.Scrollbar(self.timer_list_frame, orient='vertical')
        self.canvas.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.canvas.yview)
        self.scrollbar.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        self.timer_container = tk.Frame(self.canvas, bg=COLORS['bg'])
        self.canvas_frame = self.canvas.create_window(0, 0, window=self.timer_container, anchor='nw')
        self.timer_container.bind('<Configure>', self.on_frame_configure)

    def on_frame_configure(self, event=None):
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def setup_filter_bar(self):
        self.filter_frame = tk.Frame(self.timer_list_frame, bg=COLORS['bg'])
        self.search_label = tk.Label(self.filter_frame,
                                     text="Suche:",
                                     font=("Segoe UI", FONT_SIZES['normal']),
                                     fg=COLORS['fg'],
                                     bg=COLORS['bg'])
        
        self.search_entry = tk.Entry(self.filter_frame, font=("Segoe UI", FONT_SIZES['normal']), fg=COLORS['fg'], bg=COLORS['bg'], width=30)

        self.filter_label = tk.Label(self.filter_frame,
                                        text="Kategorie:",
                                        font=("Segoe UI", FONT_SIZES['normal']),
                                        fg=COLORS['fg'],
                                        bg=COLORS['bg'])
        
        self.filter_combo = ttk.Combobox(self.filter_frame,values= ['Alle'] + list(KATEGORIEN.keys()), state='readonly', width=18)
        self.filter_combo.set('Alle')

        self.sort_label = tk.Label(self.filter_frame,
                                      text="Sortieren:",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])
        
        self.sort_combo = ttk.Combobox(self.filter_frame, values=["Zeit", "Kategorie", "Erstelldatum"], state='readonly', width=15)
        self.sort_combo.set('Zeit')

        self.filter_frame.pack(side='top', fill='x', pady=(0, 10))
        self.search_label.pack(side='left')
        self.search_entry.pack(side='left')
        self.filter_label.pack(side='left')
        self.filter_combo.pack(side='left')
        self.sort_label.pack(side='left')
        self.sort_combo.pack(side='left')

    def format_time(self, seconds):
        seconds = int(seconds)
        stunden, rest = divmod(seconds, 3600)
        minuten, sekunden = divmod(rest, 60)
        return f"{stunden:02d}:{minuten:02d}:{sekunden:02d}"
    
    def create_timer_item(self, timer):
        item_frame = tk.Frame(self.timer_container,
                                    bg=KATEGORIEN[timer.kategorie],
                                    relief='raised',
                                    width=TIMER_WIDTH,
                                    height=TIMER_HEIGHT,
                                    bd=2)
        item_frame.pack_propagate(False)
        
        message_label = tk.Label(item_frame,
                                      text=timer.message,
                                      font=("Segoe UI", FONT_SIZES['large'], 'bold'),
                                      bg=KATEGORIEN[timer.kategorie],
                                      fg='black')
        message_label.pack(anchor='w', padx=10, pady=(10, 5))

        countdown_label = tk.Label(item_frame,
                                       text=self.format_time(timer.get_remaining_time()),
                                       font=("Segoe UI", FONT_SIZES['large']),
                                       bg=KATEGORIEN[timer.kategorie],
                                       fg='black')
        countdown_label.pack(anchor='w', padx=10, pady=5)

        typ_label = tk.Label(item_frame,
                                  text=f"Typ: {timer.recurring_type}",
                                  font=("Segoe UI", FONT_SIZES['normal']),
                                  bg=KATEGORIEN[timer.kategorie],
                                  fg='black')
        typ_label.pack(anchor='w', padx=10, pady=5)

        button_frame = tk.Frame(item_frame, bg=KATEGORIEN[timer.kategorie])
        button_frame.pack(padx=10, pady=10)

        pause_button = tk.Button(button_frame,
                                      text="Pause" if timer.status == 'aktiv' else "Resume",
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      bg=COLORS['button'],
                                      fg='white',
                                      width=10,
                                      command=lambda t_id=timer.id: self.pause_resume_timer(t_id))
        pause_button.pack(side='left', padx=5)

        edit_button = tk.Button(button_frame,
                                     text="Bearbeiten",
                                     font=("Segoe UI", FONT_SIZES['normal']),
                                     bg=COLORS['button'],
                                     fg='white',
                                     width=10,
                                     command=lambda t_id=timer.id:self.edit_timer_dialog(t_id))
        edit_button.pack(side='left', padx=5)

        duplicate_button = tk.Button(button_frame,
                                     text="Duplizieren",
                                     font=("Segoe UI", FONT_SIZES['normal']),
                                     bg=COLORS['bg'],
                                     fg='white',
                                     width=10,
                                     command=lambda t_id=timer.id: self.duplicate_timer(t_id))
        duplicate_button.pack(side='left', padx=5)

        delete_button = tk.Button(button_frame,
                                       text="Löschen",
                                       font=("Segoe UI", FONT_SIZES['normal']),
                                       bg='#E74C3C',
                                       fg='white',
                                       width=10,
                                       command=lambda t_id=timer.id: self.delete_timer(t_id))
        delete_button.pack(side='left', padx=5)
        return item_frame
    
    def update_timer_list(self):

        backup = self.canvas.yview()

        for widget in self.timer_container.winfo_children():
            widget.destroy()

        timer_liste = self.timer_manager.get_all_timers()

        # Timer soriteren

        sortieren = self.sort_combo.get()
        if sortieren == "Zeit":
            timer_liste.sort(key=lambda timer: timer.target_time or datetime.max)

        elif sortieren == "Kategorie":
            timer_liste.sort(key=lambda timer: timer.kategorie)

        elif sortieren == "Erstelldatum":
            timer_liste.sort(key=lambda timer: timer.created_at)

        suchtext = self.search_entry.get().lower()
        kategorie = self.filter_combo.get()

        # gefilterte Liste erstellen
        gefilterte_timer = []
        for timer in timer_liste:
            # Suchtext prüfen
            if suchtext and suchtext not in timer.message.lower():
                continue
            # Kategorie prüfen
            if kategorie != "Alle" and timer.kategorie != kategorie:
                continue
            gefilterte_timer.append(timer)

        # Spaltenanzahl berechnen
        canvas_breite = self.canvas.winfo_width()
        spalten = max(1, canvas_breite // TIMER_WIDTH)

        # Timer mit Grid platzieren
        for index, timer in enumerate(gefilterte_timer):
            timer_widget = self.create_timer_item(timer)
            zeile = index // spalten
            spalte = index % spalten
            timer_widget.grid(row=zeile, column=spalte, padx=5, pady=5)


        self.canvas.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(backup[0])

    def pause_resume_timer(self, timer_id):
        timer = self.timer_manager.get_timer_by_id(timer_id)
        
        if timer.status == 'aktiv':
            timer.pause()
        else:
            timer.resume()

    def delete_timer(self, timer_id):
        if messagebox.askyesno("Timer löschen", "Timer wirklich löschen?"):
            self.timer_manager.remove_timer(timer_id)

    def edit_timer_dialog(self, timer_id):
        timer = self.timer_manager.get_timer_by_id(timer_id)

        dialog = tk.Toplevel(self.root)
        dialog.title("Timer bearbeiten")
        dialog.geometry("400x600")
        dialog.config(bg=COLORS['bg'])

        # Minuten Label
        minuten_label = tk.Label(dialog,
                                 text="Minuten:",
                                 font=("Segoe UI", FONT_SIZES['normal']),
                                 fg=COLORS['fg'],
                                 bg=COLORS['bg'])
        minuten_label.pack(anchor='w', padx=20, pady=(20, 5))

        # Minuten Entry
        minuten_entry = tk.Entry(dialog,
                                 font=("Segoe UI", FONT_SIZES['normal']),
                                 width=30)
        minuten_entry.pack(padx=20, pady=(0, 10))

        # Uhrzeit Label
        uhrzeit_label = tk.Label(dialog,
                                 text="Uhrzeit(HH:MM)",
                                 font=("Segoe UI", FONT_SIZES['normal']),
                                 fg=COLORS['fg'],
                                 bg=COLORS['bg'])
        uhrzeit_label.pack(anchor='w', padx=20, pady=(20, 5))

        # Uhrzeit Entry
        uhrzeit_entry = tk.Entry(dialog,
                                 font=("Segoe UI", FONT_SIZES['normal']),
                                 width=30)
        uhrzeit_entry.pack(padx=20, pady=(0, 10))

        # Nachrichten Label
        nachricht_label = tk.Label(dialog,
                                   text="Nachricht (optional)",
                                   font=("Segoe UI", FONT_SIZES['normal']),
                                   fg=COLORS['fg'],
                                   bg=COLORS['bg'])
        nachricht_label.pack(anchor='w', padx=20, pady=(20, 5))

        # Nachricht Entry
        nachricht_entry = tk.Entry(dialog,
                                   font=("Segoe UI", FONT_SIZES['normal']),
                                   width=30)
        nachricht_entry.pack(padx=20, pady=(0, 10))

        # Kategorie Label
        kategorie_label = tk.Label(dialog,
                                   text="Kategorie:",
                                   font=("Segoe UI", FONT_SIZES['normal']),
                                   fg=COLORS['fg'],
                                   bg=COLORS['bg'])
        kategorie_label.pack(anchor='w', padx=20, pady=(20, 5))

        # Kategorie Combobox
        kategorie_combo = ttk.Combobox(dialog, values=list(KATEGORIEN.keys()), state='readonly', width=18)
        kategorie_combo.pack(padx=20, pady=(0, 10))

        # Felder mit Timer-Daten vorausfüllen
        minuten_entry.insert(0, "")
        # Uhrzeit_entry
        nachricht_entry.insert(0, timer.message)
        kategorie_combo.set(timer.kategorie)

        # Wiederholung Label
        wiederholung_label = tk.Label(dialog,
                                      text="Wiederholung:", 
                                      font=("Segoe UI", FONT_SIZES['normal']),
                                      fg=COLORS['fg'],
                                      bg=COLORS['bg'])
        wiederholung_label.pack(anchor='w', padx=20, pady=(20, 5))

        # Wiederholung Combobox
        wiederholung_combo = ttk.Combobox(dialog, values=RECURRING_TYPES, state='readonly', width=18)
        wiederholung_combo.set(timer.recurring_type)
        wiederholung_combo.pack(padx=20, pady=(0, 10))

        # Speichern Button
        save_button = tk.Button(dialog,
                                text="Speichern",
                                font=("Segoe UI", FONT_SIZES['large'], 'bold'),
                                bg=COLORS['button'],
                                fg='white',
                                width=20,
                                command=lambda: self.save_edited_timer(dialog, timer, minuten_entry, uhrzeit_entry,
                                                                       nachricht_entry, kategorie_combo, wiederholung_combo))
        save_button.pack(pady=30)

    def save_edited_timer(self, dialog, timer, minuten_entry, uhrzeit_entry, 
                      nachricht_entry, kategorie_combo, wiederholung_combo):
        
        # Eingaben holen
        minuten_text = minuten_entry.get().strip()
        uhrzeit_text = uhrzeit_entry.get().strip()
        nachricht_text = nachricht_entry.get().strip()
        
        # Timer aktualisieren
        timer.message = nachricht_text if nachricht_text else "Timer"
        timer.kategorie = kategorie_combo.get()
        timer.recurring_type = wiederholung_combo.get()
        
        # Zeit neu setzen
        if minuten_text:
            timer.set_timer_minutes(int(minuten_text))
        elif uhrzeit_text:
            timer.set_timer_time(uhrzeit_text)
        
        # Dialog schließen
        dialog.destroy()

    def duplicate_timer(self, timer_id):
        original = self.timer_manager.get_timer_by_id(timer_id)

        neuer_timer = Timer(
            message=original.message + " (Kopie)",
            kategorie=original.kategorie,
            on_complete=lambda: None,
            recurring_type=original.recurring_type,
            selected_weekdays=original.selected_weekdays,
            monthly_day=original.monthly_day,
            monthly_weekday_type=original.monthly_weekday_type,
            monthly_weekday_name=original.monthly_weekday_name
        )

        # Zeit setzen + 5 Minuten
        neuer_timer.set_timer_minutes(5)

        # Zum Manager hinzufügen
        self.timer_manager.add_timer(neuer_timer)

    def show_notification(self, message, kategorie):
        if self.sound_enabled:
            self.root.bell()
    
        notification = tk.Toplevel(self.root)
        notification.title("Timer abgelaufen")
        notification.geometry("400x200")
        notification.config(bg=KATEGORIEN[kategorie])
        notification.attributes('-topmost', True)

        # Nachrichten Label
        message_label = tk.Label(
            notification,
            text=message,
            font=("Segoe UI", 24, 'bold'),
            bg=KATEGORIEN[kategorie],
            fg='black',
            wraplength=350
        )
        message_label.pack(expand=True, pady=30)

        # OK Button
        ok_button = tk.Button(
            notification,
            text="OK", 
            font=("Segoe UI", FONT_SIZES['large'], 'bold'),
            bg='white',
            fg='black',
            width=15,
            command=notification.destroy
        )
        ok_button.pack(pady=20)

    def setup_historie_tab(self):
        self.historie_canvas = tk.Canvas(self.tab_historie, bg=COLORS['bg'])
        self.historie_scrollbar = tk.Scrollbar(self.tab_historie, orient='vertical')
        self.historie_canvas.config(yscrollcommand=self.historie_scrollbar.set)
        self.historie_scrollbar.config(command=self.historie_canvas.yview)
        self.historie_scrollbar.pack(side='right', fill='y')
        self.historie_canvas.pack(side='left', fill='both', expand=True)
        self.historie_container = tk.Frame(self.historie_canvas, bg=COLORS['bg'])
        self.historie_canvas_frame = self.historie_canvas.create_window(0, 0, window=self.historie_container, anchor='nw')
        self.historie_container.bind('<Configure>', self.on_frame_configure)

        button_frame = tk.Frame(self.tab_historie, bg=COLORS['bg'])
        button_frame.pack(side='bottom', pady=20)

        historie_leeren_button = tk.Button(button_frame,
                                           text="Historie leeren",
                                           font=("Segoe UI", FONT_SIZES['normal']),
                                           bg='#E74C3C',
                                           fg='white',
                                           width=20,
                                           command=self.clear_historie)
        historie_leeren_button.pack(pady=5)

    def clear_historie(self):
        if messagebox.askyesno("Historie leeren", "Wirklich die gesamte Historie leeren?"):
            self.timer_manager.clear_history()
            self.update_historie_list()
            
    def update_historie_list(self):
        for widget in self.historie_container.winfo_children():
            widget.destroy()

        # Abgeschlossene Timer holen
        completed_timers = self.timer_manager.get_completed_timers()

        # Für jeden Timer ein Widget erstellen
        for timer in completed_timers:
            info_frame=tk.Frame(
                self.historie_container,
                bg=KATEGORIEN[timer.kategorie],
                relief='raised',
                bd=2
            )
            info_frame.pack(fill='x', padx=10, pady=5)

            # Nachricht
            message_label = tk.Label(
                info_frame,
                text=timer.message,
                font=("Segoe UI", FONT_SIZES['large'], 'bold'),
                bg=KATEGORIEN[timer.kategorie],
                fg='black'
            )
            message_label.pack(anchor='w', padx=10, pady=5)

            # Kategorie + Typ
            info_label = tk.Label(
                info_frame,
                text=f"Kategorie: {timer.kategorie} | Typ: {timer.recurring_type}",
                font=("Segoe UI", FONT_SIZES['normal']),
                bg=KATEGORIEN[timer.kategorie],
                fg='black'
            )
            info_label.pack(anchor='w', padx=10, pady=5)

    def setup_statistik_tab(self):
        #Titel
        titel_label = tk.Label(self.tab_statistik,
                               text="📊 Statistiken",
                               font=("Segoe UI", FONT_SIZES['title'], 'bold'),
                               fg=COLORS['accent'],
                               bg=COLORS['bg'])
        titel_label.pack(pady=30)

        # Container für Statistiken
        stats_frame = tk.Frame(self.tab_statistik, bg=COLORS['bg'])
        stats_frame.pack(pady=20, padx=40, fill='both', expand=True)

        # Aktive Timer Label
        self.stats_aktiv_label = tk.Label(
            stats_frame,
            text="Aktive Timer: 0",
            font=("Segoe UI", FONT_SIZES['large']),
            fg=COLORS['fg'],
            bg=COLORS['bg']
        )
        self.stats_aktiv_label.pack(anchor='w', pady=10)

        # Abgeschlossene Timer Label
        self.stats_completed_label = tk.Label(
            stats_frame,
            text="Abgeschlossene Timer: 0",
            font=("Segoe UI", FONT_SIZES['large']),
            fg=COLORS['fg'],
            bg=COLORS['bg']
        )
        self.stats_completed_label.pack(anchor='w', pady=10)

        # Kategorien überschrift
        kategorie_titel = tk.Label(
            stats_frame,
            text="\nTimer pro Kategorie:",
            font=("Segoe UI", FONT_SIZES['large'], 'bold'),
            fg=COLORS['accent'],
            bg=COLORS['bg']
        )
        kategorie_titel.pack(anchor='w', pady=(20, 10))

        # Frame für Kategorie Statistiken
        self.kategorie_stats_frame = tk.Frame(stats_frame, bg=COLORS['bg'])
        self.kategorie_stats_frame.pack(anchor='w', padx=20)

    def update_statistik(self):
        # Stastiken vom Manager holen
        stats = self.timer_manager.get_statistics()

        # Hauptzahlen aktualisieren
        self.stats_aktiv_label.config(text=f"Aktive Timer: {stats['aktive_timer']}")
        self.stats_completed_label.config(text=f"Abgeschlossene Timer: {stats['abgeschlossene_timer']}")

        # Alte Kategorie_Labels löschen
        for widget in self.kategorie_stats_frame.winfo_children():
            widget.destroy()

        for kategorie, anzahl in stats['kategorien'].items():
            kategorie_label = tk.Label(
                self.kategorie_stats_frame,
                text=f"{kategorie}: {anzahl}",
                font=("Segoe UI", FONT_SIZES['normal']),
                fg=COLORS['fg'],
                bg=COLORS['bg']
            )
            kategorie_label.pack(anchor='w', pady=5)

    def export_timers(self):
        from tkinter import filedialog

        # Datei-Dialog öffnen
        filename = filedialog.asksaveasfilename(
            title="Timer exportieren",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        # Wenn User abgebrochen hat
        if not filename:
            return
        
        # Timer exportieren
        save_timers(self.timer_manager.get_all_timers(), filename)

        # Erfolgsmeldung
        messagebox.showinfo("Export erfolgreich", f"Timer wurden nach {filename} exportiert!")

    def import_timers(self):
        from tkinter import filedialog

        # Datei Dialog öffnen
        filename = filedialog.askopenfilename(
            title="Timer importieren", 
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )

        # Wenn User abgebrochen hat
        if not filename:
            return
        
        # Timer importieren
        imported_timers = load_timers(filename)

        # Jeden Timer zum Manager hinzufügen
        imported_count = 0
        skipped_count  = 0

        for timer in imported_timers:
            # Prüfe ob Timer bereits existiert
            is_duplicate=False
            for existing_timer in self.timer_manager.get_all_timers():
                if (existing_timer.message == timer.message and
                    existing_timer.kategorie == timer.kategorie and
                    existing_timer.recurring_type == timer.recurring_type):
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                timer.on_complete = lambda: None
                self.timer_manager.add_timer(timer)
                imported_count += 1
            else:
                skipped_count += 1


        # Erfolgsmeldung
        message = f"{imported_count} Timer wurden importiert!"
        if skipped_count > 0:
            message += f"\n{skipped_count} Duplikate wurden übersprungen"
        messagebox.showinfo("Import Erfolgreich", message)

    def setup_einstellungen_tab(self):
        # Titel
        titel_label = tk.Label(self.tab_einstellungen,
                               text="⚙️ Einstellungen",
                               font=("Segoe UI", FONT_SIZES['title'], 'bold'),
                               fg=COLORS['accent'],
                               bg=COLORS['bg']
        )
        titel_label.pack(pady=30)

        # Button Frame
        button_frame = tk.Frame(self.tab_einstellungen, bg=COLORS['bg'])
        button_frame.pack(pady=20)

        # Export Button
        export_button = tk.Button(button_frame,
                                  text="📤 Timer exportieren",
                                  font=("Segoe UI", FONT_SIZES['large']),
                                  bg=COLORS['button'],
                                  fg='white',
                                  width=25,
                                  command=self.export_timers
        )
        export_button.pack(pady=20)

        # Import Button
        import_button = tk.Button(
            button_frame,
            text="📥 Timer importieren",
            font=("Segoe UI", FONT_SIZES['large']),
            bg=COLORS['button'],
            fg='white',
            width=25,
            command=self.import_timers
        )
        import_button.pack(pady=20)

        # Erweiterte Einstellungen Button
        settings_button = tk.Button(
            button_frame,
            text="⚙️ Erweiterte Einstellungen",
            font=("Segoe UI", FONT_SIZES['large']),
            bg=COLORS['button'],
            fg='white',
            width=25,
            command=self.open_settings_dialog
        )
        settings_button.pack(pady=10)

    def open_settings_dialog(self):
        # Dialog erstellen
        dialog = tk.Toplevel(self.root)
        dialog.title("Erweiterte Einstellungen")
        dialog.geometry("400x300")
        dialog.config(bg=COLORS['bg'])

        # Titel
        titel = tk.Label(
            dialog,
            text="⚙️ Erweiterte Einstellungen",
            font=("Segoe UI", FONT_SIZES['title'], 'bold'),
            fg=COLORS['accent'],
            bg=COLORS['bg'],
        )
        titel.pack(pady=20)

        # Standardkategorie
        kategorie_label = tk.Label(
            dialog,
            text="Standardkategorie:",
            font=("Segoe UI", FONT_SIZES['normal']),
            fg=COLORS['fg'],
            bg=COLORS['bg']
        )
        kategorie_label.pack(anchor='w', padx=40, pady=(10, 5))

        self.settings_kategorie_combo = ttk.Combobox(
            dialog,
            values=list(KATEGORIEN.keys()),
            state='readonly',
            width=25
        )
        self.settings_kategorie_combo.set("Sonstiges")
        self.settings_kategorie_combo.pack(padx=40, pady=(0, 10))

        # Sound an/aus
        self.settings_sound_var = tk.IntVar(value=1)
        sound_check = tk.Checkbutton(
            dialog,
            text="Sound bei Benachrichtigung",
            variable=self.settings_sound_var,
            font=("Segoe UI", FONT_SIZES['normal']),
            fg=COLORS['fg'],
            bg=COLORS['bg'],
            selectcolor=COLORS['bg']
        )
        sound_check.pack(anchor='w', padx=40, pady=10)

        # Eigene Kategorie hinzufügen
        kategorie_titel = tk.Label(
            dialog,
            text="\nEigene Kategorie hinzufügen:",
            font=("Segoe UI", FONT_SIZES['normal'], 'bold'),
            fg=COLORS['accent'],
            bg=COLORS['bg']
        )
        kategorie_titel.pack(anchor='w', padx=40, pady=(20, 10))

        # Frame für neue Kategorie
        neue_kat_frame = tk.Frame(dialog, bg=COLORS['bg'])
        neue_kat_frame.pack(padx=40, pady=10)

        # Entry für Kategorie-Name
        neue_kat_entry = tk.Entry(
            neue_kat_frame,
            font=("Segoe UI", FONT_SIZES['normal']),
            width=20
        )
        neue_kat_entry.pack(side='left', padx=(0, 10))

        # Button für Farbe wählen
        farbe_button = tk.Button(
            neue_kat_frame,
            text="🎨 Farbe",
            font=("Segoe UI", FONT_SIZES['normal']),
            bg=COLORS['button'],
            fg='white',
            width=10,
            command=lambda: self.choose_color_for_category(neue_kat_entry, dialog)
        )
        farbe_button.pack(side='left')

        # Schließen Button 
        close_button = tk.Button(
            dialog,
            text="Schließen",
            font=("Segoe UI", FONT_SIZES['large']),
            bg=COLORS['button'],
            fg='white',
            width=15,
            command=lambda: self.close_settings_dialog(dialog)
        )
        close_button.pack(pady=30)

    def choose_color_for_category(self, entry, dialog):
        from tkinter import colorchooser

        # Kategorie-Name holen
        kategorie_name = entry.get().strip()

        # Validierung
        if not kategorie_name:
            messagebox.showerror("FEHLER", "Bitte Kategorie-name eingeben!")
            return
        
        if kategorie_name in KATEGORIEN:
            messagebox.showerror("FEHLER", "Diese Kategorie existiert bereits!")
            return
        
        # Farbwähler öffnen
        farbe = colorchooser.askcolor(title="Farbe für Kategorie wählen")

        # Wenn User abgebrochen hat
        if farbe[1] is None:
            return
        
        # Kategorie hinzufügen
        KATEGORIEN[kategorie_name] = farbe[1]

        # Einstellungen speichern
        self.save_settings_to_file()

        # Erfolgsmeldung
        messagebox.showinfo("Erfolg", f"Kategorie '{kategorie_name}' wurde hinzugefügt!")

        # Dialog schließen
        dialog.destroy()

    def load_settings(self):
        from storage import load_settings
        
        # Einstellungen laden
        settings = load_settings()
        
        # Wenn keine Einstellungen existieren, Standardwerte verwenden
        if settings is None:
            self.default_kategorie = "Sonstiges"
            self.sound_enabled = True
            return
        
        # Kategorien laden und zu KATEGORIEN hinzufügen
        if "kategorien" in settings:
            for name, farbe in settings["kategorien"].items():
                KATEGORIEN[name] = farbe
        
        # Standardkategorie laden
        self.default_kategorie = settings.get("default_kategorie", "Sonstiges")
        
        # Sound-Einstellung laden
        self.sound_enabled = settings.get("sound_enabled", True)

    def save_settings_to_file(self):
        from storage import save_settings
        
        # Einstellungen zusammenstellen
        settings = {
            "kategorien": KATEGORIEN,
            "default_kategorie": self.default_kategorie,
            "sound_enabled": self.sound_enabled
        }
        
        # Speichern
        save_settings(settings)

    def close_settings_dialog(self, dialog):
        # Einstellungen aus Dialog holen
        self.default_kategorie = self.settings_kategorie_combo.get()
        self.sound_enabled = self.settings_sound_var.get() == 1
        
        # Speichern
        self.save_settings_to_file()
        
        # Dialog schließen
        dialog.destroy()
