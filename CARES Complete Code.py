import time
import random
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
import threading
from collections import deque
import tkinter as tk
from PIL import Image, ImageTk
import matplotlib
matplotlib.use('TkAgg')

class PortableArterialHealthMonitor:
    def __init__(self):
        # Initialize sensor data buffers
        self.time_data = deque(maxlen=100)
        self.heart_rate_data = deque(maxlen=100)
        self.spo2_data = deque(maxlen=100)
        self.temp_data = deque(maxlen=100)
        self.pwv_data = deque(maxlen=100)
        self.asi_data = deque(maxlen=100)
        
        # Current readings
        self.current_time = 0
        self.heart_rate = 75
        self.spo2 = 98
        self.temperature = 36.6
        self.humidity = 45
        self.ecg_value = 2048
        self.accel_x = 0
        self.accel_y = 0
        self.accel_z = 9.8
        self.gas_value = 150
        self.pwv = 6.5
        self.asi = 5.0
        self.bpv = 10.0
        self.risk_level = "NORMAL"
        self.sensor_status = "ALL OK"
        
        # Risk score
        self.risk_score = 0
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Portable Arterial Health Monitoring System")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Create frames
        self.left_frame = tk.Frame(self.root, bg='#f0f0f0', width=300, height=700)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.left_frame.pack_propagate(False)
        
        self.right_frame = tk.Frame(self.root, bg='#f0f0f0', width=700, height=700)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Risk indicator
        self.risk_indicator = tk.Label(self.left_frame, text="NORMAL", font=("Arial", 16, "bold"), 
                                      bg="green", fg="white", width=15, height=2)
        self.risk_indicator.pack(pady=20)
        
        # Current readings
        tk.Label(self.left_frame, text="CURRENT READINGS", font=("Arial", 14, "bold"), 
                bg='#f0f0f0').pack(pady=(20, 10))
        
        self.heart_rate_label = tk.Label(self.left_frame, text="Heart Rate: 75 BPM", 
                                        font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.heart_rate_label.pack(fill=tk.X, pady=5)
        
        self.spo2_label = tk.Label(self.left_frame, text="SpO2: 98%", 
                                  font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.spo2_label.pack(fill=tk.X, pady=5)
        
        self.temp_label = tk.Label(self.left_frame, text="Temperature: 36.6°C", 
                                  font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.temp_label.pack(fill=tk.X, pady=5)
        
        self.pwv_label = tk.Label(self.left_frame, text="PWV: 6.5 m/s", 
                                 font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.pwv_label.pack(fill=tk.X, pady=5)
        
        self.asi_label = tk.Label(self.left_frame, text="ASI: 5.0", 
                                 font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.asi_label.pack(fill=tk.X, pady=5)
        
        self.risk_score_label = tk.Label(self.left_frame, text="Risk Score: 0", 
                                        font=("Arial", 12), bg='#f0f0f0', anchor="w")
        self.risk_score_label.pack(fill=tk.X, pady=5)
        
        # Prediction section
        tk.Label(self.left_frame, text="1-MONTH PREDICTION", font=("Arial", 14, "bold"), 
                bg='#f0f0f0').pack(pady=(30, 10))
        
        self.prediction_text = tk.Text(self.left_frame, height=8, width=30, font=("Arial", 10))
        self.prediction_text.pack(fill=tk.X, pady=5)
        self.prediction_text.insert(tk.END, "Current status: Normal\n\nWith no treatment:\n- Low risk of complications\n- Stable condition")
        self.prediction_text.config(state=tk.DISABLED)
        
        # Buttons
        self.simulate_abnormal_btn = tk.Button(self.left_frame, text="Simulate Abnormal Reading", 
                                              command=self.simulate_abnormal, bg="#e74c3c", fg="white")
        self.simulate_abnormal_btn.pack(pady=10)
        
        self.simulate_normal_btn = tk.Button(self.left_frame, text="Simulate Normal Reading", 
                                            command=self.simulate_normal, bg="#2ecc71", fg="white")
        self.simulate_normal_btn.pack(pady=5)
        
        # Initialize plot in right frame
        self.fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10, 8))
        self.fig.suptitle('Real-time Health Monitoring', fontsize=16, fontweight='bold')
        plt.subplots_adjust(bottom=0.15, top=0.9, left=0.1, right=0.95, hspace=0.4, wspace=0.3)
        
        # Initialize plots
        self.heart_rate_line, = ax1.plot([], [], 'r-', label='Heart Rate')
        self.spo2_line, = ax1.plot([], [], 'b-', label='SpO2')
        ax1.set_title('Heart Rate & SpO2')
        ax1.set_ylabel('Value')
        ax1.set_ylim(0, 200)
        ax1.legend(loc='upper right')
        ax1.grid(True)
        
        self.temp_line, = ax2.plot([], [], 'g-', label='Temperature')
        ax2.set_title('Body Temperature')
        ax2.set_ylabel('°C')
        ax2.set_ylim(35, 42)
        ax2.legend(loc='upper right')
        ax2.grid(True)
        
        self.pwv_line, = ax3.plot([], [], 'm-', label='PWV')
        ax3.set_title('Pulse Wave Velocity')
        ax3.set_xlabel('Time (s)')
        ax3.set_ylabel('m/s')
        ax3.set_ylim(0, 15)
        ax3.legend(loc='upper right')
        ax3.grid(True)
        
        self.asi_line, = ax4.plot([], [], 'c-', label='ASI')
        ax4.set_title('Arterial Stiffness Index')
        ax4.set_xlabel('Time (s)')
        ax4.set_ylabel('Index')
        ax4.set_ylim(0, 20)
        ax4.legend(loc='upper right')
        ax4.grid(True)
        
        # Embed matplotlib plot in tkinter
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Animation
        self.ani = FuncAnimation(self.fig, self.update_plot, interval=1000, cache_frame_data=False)
        
        # Start data simulation thread
        self.simulation_thread = threading.Thread(target=self.simulate_data)
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
        
        # Start GUI update thread
        self.update_gui()
    
    def simulate_data(self):
        """Simulate sensor data reading"""
        while True:
            self.current_time = time.time()
            
            # Simulate normal variations with occasional abnormalities
            if random.random() < 0.95:  # 95% normal readings
                self.heart_rate = max(60, min(100, self.heart_rate + random.randint(-2, 2)))
                self.spo2 = max(95, min(100, self.spo2 + random.randint(-1, 1)))
                self.temperature = max(36.0, min(37.5, self.temperature + random.uniform(-0.1, 0.1)))
            else:  # 5% abnormal readings
                self.heart_rate = random.randint(110, 160) if random.random() < 0.5 else random.randint(40, 55)
                self.spo2 = random.randint(85, 92)
                self.temperature = random.uniform(37.6, 39.5)
            
            # Calculate derived parameters
            self.pwv = 0.07 * self.heart_rate + 2.5
            self.asi = 0.15 * self.pwv * self.heart_rate / 60.0
            
            # Calculate risk score
            self.risk_score = 0
            if self.pwv > 10.0:
                self.risk_score += 3
            elif self.pwv > 8.0:
                self.risk_score += 2
            elif self.pwv > 6.0:
                self.risk_score += 1
                
            if self.heart_rate > 90:
                self.risk_score += 2
            elif self.heart_rate > 80:
                self.risk_score += 1
                
            if self.asi > 12.0:
                self.risk_score += 3
            elif self.asi > 9.0:
                self.risk_score += 2
            elif self.asi > 6.0:
                self.risk_score += 1
                
            if self.spo2 < 92:
                self.risk_score += 2
            elif self.spo2 < 95:
                self.risk_score += 1
            
            # Determine risk level
            if self.risk_score >= 8:
                self.risk_level = "DANGER"
            elif self.risk_score >= 5:
                self.risk_level = "CAUTION"
            else:
                self.risk_level = "NORMAL"
            
            # Update data buffers
            self.time_data.append(self.current_time)
            self.heart_rate_data.append(self.heart_rate)
            self.spo2_data.append(self.spo2)
            self.temp_data.append(self.temperature)
            self.pwv_data.append(self.pwv)
            self.asi_data.append(self.asi)
            
            time.sleep(1)
    
    def simulate_abnormal(self):
        """Simulate an abnormal reading when button is pressed"""
        self.heart_rate = random.randint(110, 160)
        self.spo2 = random.randint(85, 92)
        self.temperature = random.uniform(37.6, 39.5)
    
    def simulate_normal(self):
        """Simulate a normal reading when button is pressed"""
        self.heart_rate = random.randint(65, 85)
        self.spo2 = random.randint(96, 99)
        self.temperature = random.uniform(36.2, 37.2)
    
    def update_risk_indicator(self):
        """Update the risk indicator based on current risk level"""
        if self.risk_level == "NORMAL":
            self.risk_indicator.config(text="NORMAL", bg="green")
        elif self.risk_level == "CAUTION":
            self.risk_indicator.config(text="CAUTION", bg="orange")
        else:
            self.risk_indicator.config(text="DANGER", bg="red")
    
    def update_prediction(self):
        """Update the prediction text based on current risk level"""
        self.prediction_text.config(state=tk.NORMAL)
        self.prediction_text.delete(1.0, tk.END)
        
        if self.risk_level == "NORMAL":
            prediction = "Current status: Normal\n\nWith no treatment:\n- Low risk of complications (<5%)\n- Stable arterial function\n- Minimal progression expected\n- Regular monitoring recommended"
        elif self.risk_level == "CAUTION":
            prediction = "Current status: Caution\n\nWith no treatment:\n- Moderate risk of hypertension (30-40%)\n- Arterial stiffness may progress\n- Increased cardiovascular strain\n- Lifestyle changes strongly recommended"
        else:
            prediction = "Current status: Danger\n\nWith no treatment:\n- High risk of acute event (60-80%)\n- Significant arterial damage likely\n- Potential for myocardial infarction\n- Immediate medical intervention required"
        
        self.prediction_text.insert(tk.END, prediction)
        self.prediction_text.config(state=tk.DISABLED)
    
    def update_plot(self, frame):
        """Update the plot with new data"""
        # Update plot data
        if self.time_data:
            time_relative = [t - self.time_data[0] for t in self.time_data]
            
            self.heart_rate_line.set_data(time_relative, self.heart_rate_data)
            self.spo2_line.set_data(time_relative, self.spo2_data)
            self.temp_line.set_data(time_relative, self.temp_data)
            self.pwv_line.set_data(time_relative, self.pwv_data)
            self.asi_line.set_data(time_relative, self.asi_data)
            
            # Adjust x-axis limits
            for ax in [self.heart_rate_line.axes, self.spo2_line.axes, 
                       self.temp_line.axes, self.pwv_line.axes, self.asi_line.axes]:
                ax.set_xlim(0, max(time_relative) if time_relative else 1)
        
        return self.heart_rate_line, self.spo2_line, self.temp_line, self.pwv_line, self.asi_line
    
    def update_gui(self):
        """Update the GUI elements"""
        # Update labels
        self.heart_rate_label.config(text=f"Heart Rate: {self.heart_rate} BPM")
        self.spo2_label.config(text=f"SpO2: {self.spo2}%")
        self.temp_label.config(text=f"Temperature: {self.temperature:.1f}°C")
        self.pwv_label.config(text=f"PWV: {self.pwv:.1f} m/s")
        self.asi_label.config(text=f"ASI: {self.asi:.1f}")
        self.risk_score_label.config(text=f"Risk Score: {self.risk_score}")
        
        # Update risk indicator
        self.update_risk_indicator()
        
        # Update prediction
        self.update_prediction()
        
        # Schedule next update
        self.root.after(1000, self.update_gui)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    monitor = PortableArterialHealthMonitor()
    monitor.run()
