#![no_std]                                  // no use of standard library allowed
#![no_main]                                 // no main() function, instead use entry point for cortex_m_rt

use lm3s6965 as _;                          // register definitions for the LM3S6965 microcontroller
use panic_semihosting as _;                 // Routes crashes directly to QEMU console
use cortex_m_semihosting::hprintln;         // semihosted println! For debugging
use cortex_m_rt::entry;                     // entry point 

mod uart;

// Define model architecture dimensions
const INPUT_SIZE: usize = 4;
/// A statically allocated, fixed-point Dense Layer for bare-metal inference.
/// No heap allocations, no floating-point dependencies, this saves 
struct QuantizedNeuron {
    weights: [i8; INPUT_SIZE],
    bias: i32,
    scale: i32, // Fixed-point scaling factor to emulate decimals
}


impl QuantizedNeuron {
    /// Executes a forward pass: Output = Activation( (Input × Weights) + Bias )
    pub fn infer(&self, inputs: &[i8; INPUT_SIZE]) -> i8 {
        //prevent overflow by using 32bit for 8bit ooperations
        let mut accumulator: i32 = 0;
        // 1. Core Matrix Multiplication (Dot Product)
        //  8bit multipication - tranform inputs to 32-bit before execution (overflow prevention).
        for i in 0..INPUT_SIZE {
            accumulator += (inputs[i] as i32) * (self.weights[i] as i32);
        }
        // 2. Add quantization bias
        accumulator += self.bias;
        // 3. Rescale fixed-point back to 8-bit space
        accumulator /= self.scale;
        // 4. Quantized ReLU Activation Function (Clamps values between 0 and 127)
        if accumulator < 0 {
            0
        } else if accumulator > 127 {
            127
        } else {
            accumulator as i8
        }
    }
}

#[entry]
fn main() -> ! {
    hprintln!("--- Bare-Metal AI Inference Node Booted ---");
    hprintln!("Reached main successfully");
    uart::init();     // TEMPORARILY DISABLED
    hprintln!("UART0 initialized");

    let anomaly_detector = QuantizedNeuron {
        weights: [45, -20, 80, -10],
        bias: -500,
        scale: 64,
    };

    let mut sensor_data = [0i8; INPUT_SIZE];
    let mut index = 0;

    loop {
        if let Some(byte) = uart::receive_byte() {
            sensor_data[index] = byte as i8;
            index += 1;

            if index == INPUT_SIZE {
                hprintln!(
                    "Sensor: [{}, {}, {}, {}]",
                    sensor_data[0],
                    sensor_data[1],
                    sensor_data[2],
                    sensor_data[3]
                );

                let score = anomaly_detector.infer(&sensor_data);

                hprintln!("Inference score: {}", score);

                // Send result back to gateway.
                uart::send_byte(score as u8);

                index = 0;
            }
        }
    }
}
