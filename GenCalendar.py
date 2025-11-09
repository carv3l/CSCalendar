 #!/usr/bin/python
 # -*- coding: utf-8 -*-

import calendar
import locale
import datetime
#from weasyprint import HTML

HTML_TEMPLATE= "cal_template.html"
HTML_DESTINATION = "calendar_2026_v1.html"
PDF_NAME = "calendar_2026_v1.pdf"

PT_Holidays= { 
              "2026-01-01":{"display":"AN","description":"Dia de Ano Novo"},
              "2026-02-17":{"display":"C","description":"Terça feira de Carnaval"},
              "2026-04-03":{"display":"SS","description":"Sexta feira Santa"},
              "2026-04-05":{"display":"P","description":"Páscoa"},
              "2026-05-01":{"display":"T","description":"Dia do Trabalhador"},
              "2026-06-10":{"display":"PT","description":"Dia de Portugal"},
              "2026-06-29":{"display":"PM","description":"Feriado Porto de Mós"},
              "2026-08-15":{"display":"AS","description":"Assunção de Nossa Senhora"},
              "2026-10-05":{"display":"I","description":"Impantação da Republica"},
              "2026-11-01":{"display":"S","description":"Dia de Todos os santos"},
              "2026-12-01":{"display":"RI","description":"Restauração da Independencia"},
              "2026-12-08":{"display":"IC","description":"Dia da Imaculada Conceição"},
              "2026-12-25":{"display":"N","description":"Natal"},
              }


TURNOS = [
    {"name": "Manhã", "template": {0:"06/15",1:"06/15",2:"06/15",3:"06/15",4:"06/15",5:"Folga",6:"Folga"}},
    {"name": "FDS",   "template": {0:"15/02",1:"15/02",2:"Folga",3:"Folga",4:"Folga",5:"05/16",6:"08/19"}},
    {"name": "Noite", "template": {0:"Folga",1:"Folga",2:"15/02",3:"15/02",4:"15/02",5:"15/02",6:"Folga"}},
]

#PARAMETERS TO CHANGE

# TO SET IN WHAT SHIFTS INITIATE, TO MATCH LAST YEAR'S SHIFT

INITIAL_SHIFT_INDEX = 2  # 0=Manhã, 1=FDS, 2=Noite
YEAR = 2026

# Set Portuguese locale
try:
   locale.setlocale(locale.LC_TIME, 'pt_PT')
except locale.Error:
    locale.setlocale(locale.LC_TIME, 'pt_PT.UTF-8')  # Linux/macOS
    

def generate_basic_structure():

    with open(HTML_TEMPLATE,'r') as firstfile, open(HTML_DESTINATION,'w') as secondfile:
        # read content from first file
        for line in firstfile:
                # append content to second file
                secondfile.write(line)
                   
                
def generate_calendar(html_payload):
    
    # Read in the file
    with open(HTML_DESTINATION, 'r',encoding="utf-8") as file:
        filedata = file.read()

    # Replace the target string
    filedata = filedata.replace('<&nbsp;Var1>', html_payload)

    # Write the file out again
    with open(HTML_DESTINATION, 'w', encoding="utf-8") as file:
        file.write(filedata)


def generate_turno_legend(turnos):
   
    s = '<table class="turnos">\n'
    s += f'<tr><th>Turno</th><th>Seg</th><th>Ter</th><th>Qua</th><th>Qui</th><th>Sex</th><th>Sáb</th><th>Dom</th></tr>\n'

    for turno in turnos:
        s += f'<tr><td><b>{turno["name"]}</b></td>'
        for weekday in range(7):
            value = turno["template"][weekday]
            s += f'<td style="text-align:center;">{value}</td>'
            
        s += '</tr>\n'

    s += '</table>\n'
        
    # Read in the file
    with open(HTML_DESTINATION, 'r',encoding="utf-8") as file:
        filedata = file.read()
    # Replace the target string
    filedata = filedata.replace('<&nbsp;Var2>', s)

    #Write the file out again
    with open(HTML_DESTINATION, 'w', encoding="utf-8") as file:
        file.write(filedata)
    
def generate_holiday_legend(holidays):
    s = ''
    for date, info in sorted(holidays.items()):
        s += f'  <li>{info["display"]} - {info["description"]}</li>\n'
    s += '</ul>\n'
    

    
    # Read in the file
    with open(HTML_DESTINATION, 'r',encoding="utf-8") as file:
        filedata = file.read()
    # Replace the target string
    filedata = filedata.replace('<&nbsp;Var3>', s)

    #Write the file out again
    with open(HTML_DESTINATION, 'w', encoding="utf-8") as file:
        file.write(filedata)
    
    


class CustomCalendar(calendar.TextCalendar):
    # Map weekday numbers to single-letter Portuguese abbreviations
    custom_weekday_letters = ['S', 'T', 'Q', 'Q', 'S', 'S', 'D']
    
    
    def __init__(self, firstweekday = 0):
        super().__init__(firstweekday)
        self.current_year = None
        self.current_month = None
    
    def formatweekday(self, day):
        """Return custom one-letter weekday"""
        
        if self.custom_weekday_letters[day] == "S" and day==5:   # Saturday is the 5th day  
                return f'<th class="saturday" >{self.custom_weekday_letters[day]}</th>'
        elif self.custom_weekday_letters[day] == "D":
            return f'<th class="sunday">{self.custom_weekday_letters[day]}</th>'
        else:
            return f"<th>{self.custom_weekday_letters[day]}</th>"
       # return self.custom_weekday_letters[day].rjust(width)
       
       
    def formatweek(self, theweek,week_index):
        s = '<tr>'
        for d, weekday in theweek:
            s += self.formatday(d, weekday,week_index)
        s += '</tr>'
        return s
    

    def formatday(self, day, weekday, week_index):       
            
        date_str = f"{self.current_year}-{self.current_month:02d}-{day:02d}"
       
        #print(date_str)
        
        classes = []
        formated_day = ""
        
        if weekday == 5:
            classes.append("saturday")
        
        if weekday == 6:  # Saturday=5, Sunday=6
            classes.append("sunday")
            
        if(day == 0 and weekday == 6):
            return '<td class="noday sunday">&nbsp;</td>'
        elif (day == 0 and weekday == 5):
            return '<td class="noday saturday">&nbsp;</td>'
        elif (day == 0 and weekday in [0,1,2,3,4]):
            return '<td class="noday">&nbsp;</td>'
                         

        turno = TURNOS[(week_index + INITIAL_SHIFT_INDEX) % len(TURNOS)]
        template_value = turno["template"][weekday]

        if any(c.isdigit() for c in template_value):
            classes.append("workday")
            # formated_day = f'<td style="background-color: #cce5ff;">{day}</td>'        
            
        class_attr = f' class="{" ".join(classes)}"' if classes else ""
        
        if (date_str in PT_Holidays):
            formated_day = f'<td{class_attr}><b style="color:red;">{PT_Holidays[date_str]["display"]}</b></td>' 
        else:
            formated_day = f"<td{class_attr}>{day}</td>"
                       
        return formated_day
        #return f'<td{class_attr}>{day}</td>'
    
     # Format a full month
    def formatmonth(self, theyear, themonth):
        self.current_year = theyear
        self.current_month = themonth

    
        s = f'<table>\n<caption>{(calendar.month_name[themonth]).capitalize()}</caption>\n'

        # Weekday headers
        s += '<tr>' + ''.join(self.formatweekday(d) for d in range(7)) + '</tr>\n'
        # Weeks
        weeks = self.monthdays2calendar(theyear, themonth)
        for i, week in enumerate(weeks):
            s += self.formatweek(week, i) + '\n'
        s += '</table>\n'
        return s
    
    def formatyear(self, theyear, w=2, l=1, c=6, m=3):
        self.current_year = theyear  # set the year for all months
        
        s = ""
        for month in range(1, 13):
            self.current_month = month  # Set month for each iteration
            s += self.formatmonth(theyear, month) + "\n"
            
        #print(s)
        
        return super().formatyear(theyear, w, l, c, m)

generate_basic_structure()
    

cal = CustomCalendar(firstweekday=0)

html_payload = ""

for i, month in enumerate(range(1, 13), start=1):
    html_payload  += cal.formatmonth(YEAR, month)

    if i % 3 == 0:
        html_payload  += '<div style="clear: both;"></div>\n'
     

generate_calendar(html_payload)

generate_turno_legend(TURNOS)
generate_holiday_legend(PT_Holidays)





#HTML(HTML_DESTINATION).write_pdf(PDF_NAME)

# # Save to file
# with open("calendar_2026_v1.html", "w", encoding="utf-8") as f:
#     f.write(html_payload)