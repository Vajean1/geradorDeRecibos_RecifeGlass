from datetime import date, datetime
from zoneinfo import ZoneInfo


today = str(date.today()).replace('-', '')
print(today)
print(datetime.now(ZoneInfo('America/Sao_Paulo')).day)
