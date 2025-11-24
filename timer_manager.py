from timer import Timer 

class TimerManager:
    def __init__(self):

        self.timers = []
        self.completed_timers = []
        self.next_id = 1
        self.auto_save_callback = None

    def add_timer(self, timer):
        
        timer.id = self.next_id
        self.next_id += 1
        self.timers.append(timer)

        if self.auto_save_callback:
            self.auto_save_callback()
        return timer
    
    def remove_timer(self, timer_id):
        self.timers = [t for t in self.timers if t.id != timer_id]

        if self.auto_save_callback:
            self.auto_save_callback()

    def check_all_timers(self):
        for timer in self.timers[:]:
            if timer.check():
                
                if timer.recurring_type != "Einmalig":
                    timer.calculate_next_occurrence()
                else:
                    self.completed_timers.append(timer)
                    self.timers.remove(timer)

        if self.auto_save_callback:
            self.auto_save_callback()

    def get_all_timers(self):
        return self.timers
    
    def get_completed_timers(self):
        return self.completed_timers
    
    def get_timer_by_id(self, timer_id):
        for timer in self.timers:
            if timer.id == timer_id:
                return timer
            
        return None
    
    def clear_history(self):
        self.completed_timers.clear()

    def get_statistics(self):
        kategorien_count = {}
        for timer in self.timers:
            kategorie = timer.kategorie
            if kategorie in kategorien_count:
                kategorien_count[kategorie] += 1
            else:
                kategorien_count[kategorie] = 1

        for timer in self.completed_timers:
            kategorie = timer.kategorie
            if kategorie in kategorien_count:
                kategorien_count[kategorie] += 1
            else:
                kategorien_count[kategorie] = 1

        return {
            "kategorien": kategorien_count,
            "aktive_timer": len(self.timers),
            "abgeschlossene_timer": len(self.completed_timers)
        }
