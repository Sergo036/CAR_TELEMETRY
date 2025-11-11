from src.constants import BLACK_BOX_FILE_NAME,VERSION,BLACK_BOX_HEADER

class BlackBox ():
    def __init__(self):
        self.bb_file_name=BLACK_BOX_FILE_NAME
        self.version = VERSION+"\n"
        self.header = BLACK_BOX_HEADER
        # self.write_type=''
        self._write_header()
        
            
    def _csv_escape(self,value):
        value = str(value)
        if ',' in value or '"' in value or '\n' in value:
            value = value.replace('"', '""')
            value = f'"{value}"'
        return value
    
    def _write_header(self):
        headers = [{"write_type":"w","line":self.version},{"write_type":"a","line":self.header}]
        for header in headers:
            self._write(header["write_type"],header["line"])

    
    def _write(self,write_type,data):
        try:
            with open (self.bb_file_name,write_type) as f:
                line = data
                if  write_type == "a":
                    line = str(data)+"\n"
                    line.replace(",",";")
                    line.replace("[","")
                    line.replace("]","")
                    # line = ';'.join(self._csv_escape(x) for x in data) + '\n'
                f.write(line)
        except Exception as e:
            print(f"Ошибка: {e}")

    def write(self,line):
        self._write("a",line)

black_box = BlackBox()

# data = [
#     ['Анна', 25, 'Москва'],
#     ['Иван', 30, 'Санкт-Петербург'],
#     ['Мария', 28, 'Казань']
# ]

# for i in data:
#     bb.write(i)


# def csv_escape(value):
#     """Экранирование значений для CSV"""
#     value = str(value)
#     if ',' in value or '"' in value or '\n' in value:
#         value = value.replace('"', '""')  # Экранируем кавычки
#         value = f'"{value}"'  # Оборачиваем в кавычки
#     return value

# def write_to_csv_advanced(filename, data):
#     with open(filename, 'w') as f:
#         for row in data:
#             line = ','.join(csv_escape(x) for x in row) + '\n'
#             f.write(line)

# # Использование
# data = [
#     ['Продукт', 'Цена', 'Описание'],
#     ['Яблоки', 100, 'Свежие, красные'],
#     ['Бананы', 80, 'Спелые "экстра"'],
#     ['Молоко', 65, 'Деревенское\nпарное']
# ]

# write_to_csv_advanced('BlackBox.csv', data)