from datetime import datetime, timedelta
from constants import WEEKDAYS

class Timer:
    def __init__(self, message, kategorie, on_complete,
                 recurring_type="Einmalig",
                 selected_weekdays=None,
                 monthly_day=None,
                 monthly_weekday_type=None,
                 monthly_weekday_name=None):
        # Basis-Attribute
        self.id = None
        self.message = message
        self.kategorie = kategorie
        self.target_time = None
        self.status = 'aktiv'
        self.created_at = datetime.now()
        self.on_complete = on_complete
        
        # Recurring-Attribute
        self.recurring_type = recurring_type
        self.selected_weekdays = selected_weekdays if selected_weekdays else []
        self.monthly_day = monthly_day
        self.monthly_weekday_type = monthly_weekday_type
        self.monthly_weekday_name = monthly_weekday_name
        self.last_occurrence = None

    def set_timer_minutes(self, minuten):
        self.target_time = datetime.now() + timedelta(minutes=minuten)

    def set_timer_time(self, time_string):
        zeit = time_string.split(":")
        x = int(zeit[0])
        y = int(zeit[1])
        zielzeit = datetime.now().replace(hour=x, minute=y, second=0, microsecond=0)
        if datetime.now() >= zielzeit:
            zielzeit += timedelta(days=1)
        self.target_time = zielzeit

    def check(self):
        if self.target_time is None:
            return False

        if datetime.now() >= self.target_time and self.status == 'aktiv':
            self.on_complete()
            return True
        
        return False
    
    def pause(self):
        if self.target_time:
            verbleibend = (self.target_time - datetime.now()).total_seconds()
            self.remaining_seconds = verbleibend
        self.status = 'pausiert'

    def resume(self):
        if hasattr(self, 'remaining_seconds'):
            self.target_time = datetime.now() + timedelta(seconds=self.remaining_seconds)
        self.status = 'aktiv'

    def get_remaining_time(self):

        if self.target_time is None:
            return 0

        if self.status == 'pausiert':
            return self.remaining_seconds
        
        verbleibend = (self.target_time - datetime.now()).total_seconds()

        return max(0, verbleibend)
    
    def calculate_next_occurrence(self):
        if self.recurring_type == "Täglich":
            self.target_time += timedelta(days=1)

        elif self.recurring_type == "Wöchentlich":
            for tage in range(1, 8):
                naechster_tag = self.target_time + timedelta(days=tage)

                wochentag_nummer = naechster_tag.weekday()

                wochentag_name = WEEKDAYS[wochentag_nummer]

                if wochentag_name in self.selected_weekdays:
                    self.target_time = naechster_tag
                    break
        
        elif self.recurring_type == "2-Wöchentlich":
            self.target_time += timedelta(days=14)

        elif self.recurring_type == "Monatlich (fixer Tag)":
            aktuelles_jahr = self.target_time.year
            aktueller_monat = self.target_time.month

            # Nächsten Monat berechnen
            if aktueller_monat == 12:
                naechster_monat = 1
                naechstes_jahr = aktuelles_jahr + 1

            else:
                naechster_monat = aktueller_monat + 1
                naechstes_jahr = aktuelles_jahr

            # Versuche, den Tag zu setzen

            try:
                self.target_time = self.target_time.replace(
                    year=naechstes_jahr,
                    month=naechster_monat,
                    day=self.monthly_day
                )
            
            except ValueError:
                if naechster_monat == 12:
                    erster_des_uebernaechsten = self.target_time.replace(
                        year=naechstes_jahr + 1,
                        month = 1,
                        day = 1
                    )
                else:
                    erster_des_uebernaechsten = self.target_time.replace(
                        year=naechstes_jahr,
                        month=naechster_monat + 1,
                        day = 1
                    )
                letzter_tag = erster_des_uebernaechsten - timedelta(days=1)
                self.target_time = letzter_tag.replace(
                    hour=self.target_time.hour,
                    minute=self.target_time.minute,
                    second=self.target_time.second
                )

        elif self.recurring_type == "Monatlich (Wochentag)":
            aktuelles_jahr = self.target_time.year
            aktueller_monat = self.target_time.month

            # Nächsten Monat berechnen
            if aktueller_monat == 12:
                naechster_monat = 1
                naechstes_jahr = aktuelles_jahr + 1

            else:
                naechster_monat = aktueller_monat + 1
                naechstes_jahr = aktuelles_jahr

            # Ersten des Monats mit Uhrzeit
            erster_des_monats = datetime(
                naechstes_jahr, naechster_monat, 1,
                hour=self.target_time.hour,
                minute=self.target_time.minute,
                second=self.target_time.second
            )

            # Finde erstes Workommnis des gewünchten Wochentags
            ziel_wochentag = WEEKDAYS.index(self.monthly_weekday_name)

            # Schleife durchj die ersten 7 Tage
            erster_wochentag = None
            for tag_offset in range(7):
                aktueller_tag = erster_des_monats + timedelta(days=tag_offset)
                if aktueller_tag.weekday() == ziel_wochentag:
                    erster_wochentag = aktueller_tag
                    break
            
            # Je nach Typ, Wochen addieren:
            if self.monthly_weekday_type == "erster":
                self.target_time = erster_wochentag
            elif self.monthly_weekday_type == "zweiter":
                self.target_time = erster_wochentag + timedelta(weeks=1)
            elif self.monthly_weekday_type == "dritter":
                self.target_time = erster_wochentag + timedelta(weeks=2)
            elif self.monthly_weekday_type == "vierter":
                self.target_time = erster_wochentag + timedelta(weeks=3)
            elif self.monthly_weekday_type == "letzter":
                # Specialfall: Finde das letzte Vorkommnis
                # Starte mit dem vierten (erster + 3)
                letzter_wochentag = erster_wochentag + timedelta(weeks=3)

                # Prüfe ob es noch einen 5. gibt
                fuenfter = erster_wochentag + timedelta(weeks= 4)

                # Wenn der 5. noch im gleichen Monat ist, nutze ihn
                if fuenfter.month == naechster_monat:
                    letzter_wochentag = fuenfter

                self.target_time = letzter_wochentag

    def finde_ersten_wochentag(self, jahr, monat, wochentag_name):
        # Starte am 1. des Monats
        erster = datetime(jahr, monat, 1,
                          hour =self.target_time.hour,
                          minute = self.target_time.minute,
                          second = self.target_time.second)

        # Wochentag-Nummer des gewünschten Tages
        ziel_wochentag = WEEKDAYS.index(wochentag_name)

        # Schleife durch die ersten 7 Tage
        for tag_offset in range(7):
            aktueller_tag = erster + timedelta(days=tag_offset)
            if aktueller_tag.weekday() == ziel_wochentag:
                return aktueller_tag
            
        return None
    
    def to_dict(self):
        return {
            "id": self.id,
            "message": self.message,
            "kategorie": self.kategorie,
            "target_time": self.target_time.isoformat() if self.target_time else None,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "recurring_type": self.recurring_type,
            "selected_weekdays": self.selected_weekdays,
            "monthly_day": self.monthly_day,
            "monthly_weekday_type": self.monthly_weekday_type,
            "monthly_weekday_name": self.monthly_weekday_name,
            "last_occurrence": self.last_occurrence.isoformat() if self.last_occurrence else None       
        }
    
    @classmethod
    def from_dict(cls, data):
        # Erstelle neues Timer-Objekt mit Basis-Parameter
        timer = cls(
            message = data["message"],
            kategorie = data["kategorie"],
            on_complete = None,
            recurring_type = data["recurring_type"],
            selected_weekdays = data["selected_weekdays"],
            monthly_day = data["monthly_day"],
            monthly_weekday_type = data["monthly_weekday_type"],
            monthly_weekday_name = data["monthly_weekday_name"]
        )

        # Setze zusätzliche Attribute manuell
        timer.id = data["id"]
        timer.status = data["status"]

        # Konvertiere datetime-String zurück
        timer.target_time = datetime.fromisoformat(data["target_time"]) if data["target_time"] else None
        timer.created_at = datetime.fromisoformat(data["created_at"])
        timer.last_occurrence = datetime.fromisoformat(data["last_occurrence"]) if data["last_occurrence"] else None

        return timer