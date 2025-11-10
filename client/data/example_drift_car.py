import time
from drift_angle import DriftAngleSensor

def main():
    # Инициализация сенсора
    print("Инициализация сенсора дрифта...")
    sensor = DriftAngleSensor(
        i2c_bus=0,
        scl_pin=22, 
        sda_pin=21,
        mpu_addr=0x68,
        compass_addr=0x1E
    )
    
    # Калибровка (выполнить один раз при неподвижном датчике)
    print("\n=== КАЛИБРОВКА MPU6050 ===")
    sensor.calibrate_mpu(samples=500)
    
    if sensor.compass_available:
        print("\n=== КАЛИБРОВКА КОМПАСА ===")
        sensor.calibrate_compass(samples=300)
    
    print("\n=== НАЧАЛО ИЗМЕРЕНИЙ ===")
    print("Нажмите Ctrl+C для остановки")
    
    try:
        while True:
            # Получение углов
            drift_angle, roll, pitch, heading = sensor.calculate_drift_angle()
            
            # Определение направления
            direction_text, direction_code = sensor.get_drift_direction(drift_angle)
            
            # Вывод результатов
            print("\n" + "="*50)
            print(f"Угол дрифта: {drift_angle:7.2f}°")
            print(f"Направление: {direction_text}")
            print(f"Крен:        {roll:7.2f}°")
            print(f"Тангаж:      {pitch:7.2f}°")
            
            if sensor.compass_available:
                print(f"Азимут:      {heading:7.2f}°")
            
            # Дополнительная информация для отладки
            if abs(drift_angle) > 45:
                print("⚠️  СИЛЬНЫЙ ДРИФТ!")
            
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\nИзмерение остановлено")

if __name__ == "__main__":
    main()