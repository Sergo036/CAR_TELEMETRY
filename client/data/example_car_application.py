import time
from drift_angle import DriftAngleSensor

class DriftMonitor:
    def __init__(self):
        self.sensor = DriftAngleSensor()
        self.drift_start_time = None
        self.max_drift_angle = 0
        
    def setup(self):
        """Настройка системы"""
        print("Настройка монитора дрифта...")
        self.sensor.calibrate_mpu(500)
        if self.sensor.compass_available:
            self.sensor.calibrate_compass(300)
        print("Система готова!")
    
    def monitor_drift(self):
        """Мониторинг дрифта в реальном времени"""
        print("Запуск мониторинга дрифта...")
        
        while True:
            angle, roll, pitch, heading = self.sensor.calculate_drift_angle()
            
            # Обнаружение начала дрифта
            if abs(angle) > 30 and self.drift_start_time is None:
                self.drift_start_time = time.ticks_ms()
                self.max_drift_angle = abs(angle)
                print(f"🚗 ДРИФТ НАЧАЛСЯ! Угол: {angle:.1f}°")
            
            # Обновление максимального угла во время дрифта
            elif self.drift_start_time is not None:
                self.max_drift_angle = max(self.max_drift_angle, abs(angle))
                
                # Конец дрифта
                if abs(angle) < 15:
                    duration = time.ticks_diff(time.ticks_ms(), self.drift_start_time) / 1000
                    print(f"✅ ДРИФТ ЗАВЕРШЕН! Длительность: {duration:.1f}с, Макс. угол: {self.max_drift_angle:.1f}°")
                    self.drift_start_time = None
                    self.max_drift_angle = 0
            
            # Вывод текущего состояния
            direction, _ = self.sensor.get_drift_direction(angle)
            print(f"Угол: {angle:6.1f}° | {direction:15} | Крен: {roll:5.1f}°", end='\r')
            
            time.sleep(0.05)

if __name__ == "__main__":
    monitor = DriftMonitor()
    monitor.setup()
    monitor.monitor_drift()