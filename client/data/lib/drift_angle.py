import math
import time
from machine import I2C, Pin

class DriftAngleSensor:
    def __init__(self, i2c_bus=0, scl_pin=22, sda_pin=21, mpu_addr=0x68, compass_addr=0x1E):
        """
        Инициализация сенсора угла дрифта
        
        Args:
            i2c_bus: номер I2C шины
            scl_pin: пин SCL
            sda_pin: пин SDA
            mpu_addr: адрес MPU6050
            compass_addr: адрес компаса HMC5883L
        """
        self.i2c = I2C(i2c_bus, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=400000)
        self.mpu_addr = mpu_addr
        self.compass_addr = compass_addr
        self.compass_available = False
        
        # Инициализация MPU6050
        self._init_mpu6050()
        
        # Попытка инициализации компаса
        self._init_compass()
        
        # Калибровочные значения
        self.gyro_offsets = [0, 0, 0]
        self.accel_offsets = [0, 0, 0]
        self.compass_offsets = [0, 0, 0]
        self.compass_scale = [1.0, 1.0, 1.0]
        
        # Переменные фильтра
        self.angle_x = 0
        self.angle_y = 0
        self.angle_z = 0
        self.last_time = time.ticks_ms()
        
        # Настройки фильтра
        self.alpha = 0.96  # Коэффициент комплементарного фильтра
        self.compass_weight = 0.02  # Вес компаса в фильтрации
        
    def _init_mpu6050(self):
        """Инициализация MPU6050"""
        try:
            # Выход из sleep режима
            self.i2c.writeto_mem(self.mpu_addr, 0x6B, b'\x00')
            # Гироскоп ±250°/s
            self.i2c.writeto_mem(self.mpu_addr, 0x1B, b'\x00')
            # Акселерометр ±2g
            self.i2c.writeto_mem(self.mpu_addr, 0x1C, b'\x00')
            print("MPU6050 инициализирован")
        except Exception as e:
            print(f"Ошибка инициализации MPU6050: {e}")
    
    def _init_compass(self):
        """Инициализация компаса HMC5883L"""
        try:
            # Регистр конфигурации A: 8-среднее усреднение, 15Hz обновление, нормальное измерение
            self.i2c.writeto_mem(self.compass_addr, 0x00, b'\x70')
            # Регистр режима: непрерывное измерение
            self.i2c.writeto_mem(self.compass_addr, 0x02, b'\x00')
            self.compass_available = True
            print("HMC5883L компас инициализирован")
        except Exception as e:
            print(f"Компас не найден: {e}. Работа без компаса.")
            self.compass_available = False
    
    def _read_raw_mpu(self, addr):
        """Чтение сырых данных с MPU6050"""
        try:
            high = self.i2c.readfrom_mem(self.mpu_addr, addr, 1)[0]
            low = self.i2c.readfrom_mem(self.mpu_addr, addr + 1, 1)[0]
            value = (high << 8) | low
            if value > 32768:
                value = value - 65536
            return value
        except:
            return 0
    
    def _read_raw_compass(self):
        """Чтение сырых данных с компаса"""
        if not self.compass_available:
            return 0, 0, 0
        
        try:
            data = self.i2c.readfrom_mem(self.compass_addr, 0x03, 6)
            x = (data[0] << 8) | data[1]
            z = (data[2] << 8) | data[3]
            y = (data[4] << 8) | data[5]
            
            if x > 32767: x -= 65536
            if y > 32767: y -= 65536
            if z > 32767: z -= 65536
            
            return x, y, z
        except:
            return 0, 0, 0
    
    def get_accel_data(self):
        """Получение данных акселерометра (g)"""
        accel_x = self._read_raw_mpu(0x3B) / 16384.0 - self.accel_offsets[0]
        accel_y = self._read_raw_mpu(0x3D) / 16384.0 - self.accel_offsets[1]
        accel_z = self._read_raw_mpu(0x3F) / 16384.0 - self.accel_offsets[2]
        return accel_x, accel_y, accel_z
    
    def get_gyro_data(self):
        """Получение данных гироскопа (°/s)"""
        gyro_x = self._read_raw_mpu(0x43) / 131.0 - self.gyro_offsets[0]
        gyro_y = self._read_raw_mpu(0x45) / 131.0 - self.gyro_offsets[1]
        gyro_z = self._read_raw_mpu(0x47) / 131.0 - self.gyro_offsets[2]
        return gyro_x, gyro_y, gyro_z
    
    def get_compass_data(self):
        """Получение данных компаса (нормализованные значения)"""
        x, y, z = self._read_raw_compass()
        x = (x - self.compass_offsets[0]) * self.compass_scale[0]
        y = (y - self.compass_offsets[1]) * self.compass_scale[1]
        z = (z - self.compass_offsets[2]) * self.compass_scale[2]
        return x, y, z
    
    def get_compass_heading(self):
        """Получение азимута компаса в градусах"""
        if not self.compass_available:
            return 0
        
        x, y, z = self.get_compass_data()
        
        # Расчет азимута
        heading = math.atan2(y, x) * (180 / math.pi)
        
        # Коррекция наклонов (используя данные акселерометра)
        accel_x, accel_y, accel_z = self.get_accel_data()
        pitch = math.asin(-accel_x)
        roll = math.asin(accel_y / math.cos(pitch))
        
        # Компенсация наклона
        x_comp = x * math.cos(pitch) + z * math.sin(pitch)
        y_comp = x * math.sin(roll) * math.sin(pitch) + y * math.cos(roll) - z * math.sin(roll) * math.cos(pitch)
        
        heading = math.atan2(y_comp, x_comp) * (180 / math.pi)
        
        # Нормализация
        if heading < 0:
            heading += 360
        if heading > 360:
            heading -= 360
            
        return heading
    
    def calibrate_mpu(self, samples=1000):
        """Калибровка MPU6050"""
        print("Калибровка MPU6050... Не двигайте датчик!")
        
        gx_sum, gy_sum, gz_sum = 0, 0, 0
        ax_sum, ay_sum, az_sum = 0, 0, 0
        
        for i in range(samples):
            gx, gy, gz = self.get_gyro_data()
            ax, ay, az = self.get_accel_data()
            
            gx_sum += gx
            gy_sum += gy
            gz_sum += gz
            ax_sum += ax
            ay_sum += ay
            az_sum += az
            
            if i % 100 == 0:
                print(f"Прогресс: {i/samples*100:.1f}%")
            time.sleep(0.01)
        
        self.gyro_offsets = [gx_sum/samples, gy_sum/samples, gz_sum/samples]
        self.accel_offsets = [ax_sum/samples, ay_sum/samples, (az_sum/samples) - 1.0]
        
        print("Калибровка MPU6050 завершена!")
    
    def calibrate_compass(self, samples=500):
        """Калибровка компаса (вращайте датчик по всем осям)"""
        if not self.compass_available:
            print("Компас не доступен для калибровки")
            return
        
        print("Калибровка компаса... Медленно вращайте датчик по всем осям!")
        
        x_min = y_min = z_min = float('inf')
        x_max = y_max = z_max = float('-inf')
        
        for i in range(samples):
            x, y, z = self._read_raw_compass()
            
            x_min = min(x_min, x)
            x_max = max(x_max, x)
            y_min = min(y_min, y)
            y_max = max(y_max, y)
            z_min = min(z_min, z)
            z_max = max(z_max, z)
            
            if i % 50 == 0:
                print(f"Прогресс: {i/samples*100:.1f}%")
            time.sleep(0.05)
        
        # Расчет смещений и масштабов
        self.compass_offsets[0] = (x_max + x_min) / 2
        self.compass_offsets[1] = (y_max + y_min) / 2
        self.compass_offsets[2] = (z_max + z_min) / 2
        
        x_scale = (x_max - x_min) / 2
        y_scale = (y_max - y_min) / 2
        z_scale = (z_max - z_min) / 2
        
        avg_scale = (x_scale + y_scale + z_scale) / 3
        
        self.compass_scale[0] = avg_scale / x_scale
        self.compass_scale[1] = avg_scale / y_scale
        self.compass_scale[2] = avg_scale / z_scale
        
        print("Калибровка компаса завершена!")
    
    def calculate_drift_angle(self):
        """
        Расчет угла дрифта с использованием комплементарного фильтра
        и коррекцией по компасу
        
        Returns:
            drift_angle: угол дрифта в градусах (-180 до 180)
            roll: крен в градусах
            pitch: тангаж в градусах
            heading: азимут в градусах (0-360)
        """
        # Расчет времени
        current_time = time.ticks_ms()
        dt = time.ticks_diff(current_time, self.last_time) / 1000.0
        self.last_time = current_time
        
        if dt <= 0:
            return self.angle_z, self.angle_x, self.angle_y, 0
        
        # Чтение данных
        accel_x, accel_y, accel_z = self.get_accel_data()
        gyro_x, gyro_y, gyro_z = self.get_gyro_data()
        compass_heading = self.get_compass_heading() if self.compass_available else 0
        
        # Углы из акселерометра
        accel_roll = math.atan2(accel_y, math.sqrt(accel_x**2 + accel_z**2)) * (180/math.pi)
        accel_pitch = math.atan2(-accel_x, math.sqrt(accel_y**2 + accel_z**2)) * (180/math.pi)
        
        # Интегрирование гироскопа
        gyro_roll = self.angle_x + gyro_x * dt
        gyro_pitch = self.angle_y + gyro_y * dt
        gyro_yaw = self.angle_z + gyro_z * dt
        
        # Комплементарный фильтр для крена и тангажа
        self.angle_x = self.alpha * gyro_roll + (1 - self.alpha) * accel_roll
        self.angle_y = self.alpha * gyro_pitch + (1 - self.alpha) * accel_pitch
        
        # Комбинирование гироскопа и компаса для рыскания
        if self.compass_available:
            # Преобразование азимута компаса в формат -180 до 180
            compass_yaw = compass_heading
            if compass_yaw > 180:
                compass_yaw -= 360
            
            # Комплементарный фильтр с коррекцией компаса
            self.angle_z = (1 - self.compass_weight) * gyro_yaw + self.compass_weight * compass_yaw
        else:
            # Только гироскоп
            self.angle_z = gyro_yaw
        
        # Нормализация угла дрифта
        drift_angle = self.angle_z % 360
        if drift_angle > 180:
            drift_angle -= 360
        
        return drift_angle, self.angle_x, self.angle_y, compass_heading
    
    def get_drift_direction(self, angle, threshold=10):
        """Определение направления дрифта"""
        if abs(angle) < threshold:
            return "Прямо", "CENTER"
        elif angle > 0:
            return f"Правый дрифт", "RIGHT"
        else:
            return f"Левый дрифт", "LEFT"
    
    def reset_angles(self):
        """Сброс углов"""
        self.angle_x = 0
        self.angle_y = 0
        self.angle_z = 0
        self.last_time = time.ticks_ms()