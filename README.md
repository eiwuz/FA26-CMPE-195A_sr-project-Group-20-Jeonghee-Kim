# The True Tuner

> A device which will automatically tune a six-string guitar, all done within a single strum of each string.

## Team

| Name | GitHub | Email |
|------|--------|-------|
| Yve Do | [@eiwuz](https://github.com/eiwuz) | yve.do@sjsu.edu |
| Edmond Luong | [@EdLu30](https://github.com/EdLu30) | edmond.luong@sjsu.edu |
| Alan Ho | [@ann7vip-coder](https://github.com/ann7vip-coder) | alan.ho@sjsu.edu |
| David Aguiniga | [@MrHitaDavid3](https://github.com/MrHitaDavid3) | david.aaguiniga@sjsu.edu |

**Advisor:** Jeonghee Kim

---

## Problem Statement

There are many people with disabilities which hinder their ability to pick up, learn, and even play the guitar. For instance, People with arthritis or hand dystonia may struggle to tune guitars. This causes many people to get discouraged to learn and pick up this instrument.

## Solution

The True Tuner solves this problem: it tunes a guitar for the user. It does this with minimal hand movement, is easy on the joints, and doesn't need to be adjusted every time the user wants to retune their instrument.

## Proof of Concept Scope
The Proof of Concept focuses on the riskiest part of True Tuner. Here we must demonstrate that a guitar's string frequency is able to get detected and then converted into a tuning decision that can be passed to a motor-control system.

The PoC is intended to demonstrate the following end-to-end flow:
1. A guitar string signal is captured as a test signal
2. The captured signal is then processed to aid in estimatating its frequency
3. The measured frequency would now get compared with the selected string's target frequency
4. The system identifies the tunning of the string, so whether it's sharp, flat, or even within the acceptable tuning range
5. The user interface would display the tuning result, and our motor-control logic identifies the required adjustment direction and how much torque is needed

The initial PoC uses a standard six-string guitar in standard tuning. However, this is a draft of the final product. At the moment, the scope of the product limit's how much is implemented. So a final enclosure, permanent guitar installation, support for every tuning-peg design, bass-guitar support, alternate tunings, and a fully polished production interface are not going to get implemented.

### Key Features

- The device will be able to filter out each string in order based on their frequency
- Each peg will be able to be tuned without the user, since it will rely on the motor attached
- The device will have a graphical user interface which will display the tunning of the string(s)

---

## Demo

Demo video link: https://drive.google.com/file/d/1nV1WOJnTEm_JX6USkTODTLekR4auNFUw/view?usp=sharing
This is a demo for the filtering and tuning part but we have to do something to it so we can use it onto a fpga board

Demo videe link: https://drive.google.com/file/d/1b_kyGDyVvAQRWmnTQMxEdxrGvac-4S5W/view?usp=sharing
Testing the motor that is going to be tuning the guitar

**Live Demo:** [URL if deployed]

---

## Screenshots
Matlab first version of what graph we should get

<img width="551" height="520" alt="image" src="https://github.com/user-attachments/assets/010e8a22-18e5-49a9-b5ec-bd6cb4931a3a" />

Testing the motor with a breadboard

<img width="4000" height="3000" alt="image" src="https://github.com/user-attachments/assets/72404783-0a61-4d9f-bfa5-51113d069c18" />


---

## Tech Stack

| Category | Technology |
|----------|------------|
| Interface | MATLAB GUI tools as well as Python|
| Signal processing | MATLAB |
| Embedded control | Arduino and/or Verilog |
| Hardware | Microphone and motors|
| Mechanical design | Onshape and 3D printing |
| 3D printer | Bambu P1S or equivalent |
| Version control | Git and GitHub|

## System Architecture
The following are the main four stages of our system:

<img width="290" height="572" alt="image" src="https://github.com/user-attachments/assets/d71ff918-a365-416c-8bd7-1b1a926bc561" />



---

## Getting Started

### Prerequisites

#### Software
- MATLAB with the required GUI and signal-processing suppor
- Arduino IDE and the board support package for the selected Arduino board
- A Verilog simulator, if running the FPGA modules or frequency simulation
- Git

#### Hardware
- Six-string guitar
- Microphone or other supported audio-input device
- Microcontroller and/or FPGA board used by the project
- Stepper motor and motor driver
- Wiring, power supply, and an adjustable motor-to-peg attachment
- 3D printer for the motor adapter, if the printed design is being tested

### Installation

```bash
# Clone the repository
git clone https://github.com/SJSU-CMPE-195/FA26-CMPE-195A_sr-project-Group-20-Jeonghee-Kim.git
cd FA26-CMPE-195A_sr-project-Group-20-Jeonghee-Kim

# Install dependencies
# This project uses MATLAB, Arduino, and/or Verilog.
# No additional web dependencies are required.

# Set up environment variables
# No environment variables are required.

# Run database migrations (if applicable)
# No database migrations are required.
```
### Running Locally

```bash
# Open MATLAB and open the main True Tuner MATLAB file.
# Add the project folder to the MATLAB path.

# Connect the microphone and Arduino or FPGA hardware, if needed.

# Select the guitar string, pluck it, and check the frequency
# and tuning status shown by the interface.

# The motor should turn the tuning peg in the correct direction.
```

### Running Tests

```bash
# Test the system using the target guitar frequencies:
# E2: 82.41 Hz
# A2: 110.00 Hz
# D3: 146.83 Hz
# G3: 196.00 Hz
# B3: 246.94 Hz
# E4: 329.63 Hz

# Check whether each frequency is identified as sharp,
# flat, or in tune.

# Also test the system with background noise to make
# sure it can still detect the correct tuning direction.

# The microphone, motor, and tuning-peg movement
# will be verified through the demonstration video.
```

### Running the PoC
```bash

1. Open MATLAB
2. Open the True Tuner project or main MATLAB file
3. Connect the microphone and controller hardware, if using hardware mode
4. Select the guitar string that will be tuned
5. Pluck the selected string
6. Observe the detected frequency and tuning status in the interface
7. Verify that the motor turns the tuning peg in the correct direction
   
If the project includes a simulation file, run it in MATLAB before connecting the physical hardware:
% Replace main.m with the team's actual MATLAB startup file.
run('main.m')
```
Note: this will be subject to change with future updates to GitHub files.

---

## API Reference

<details>
<summary>Click to expand API endpoints</summary>

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/resource` | Get all resources |
| GET | `/api/resource/:id` | Get resource by ID |
| POST | `/api/resource` | Create new resource |
| PUT | `/api/resource/:id` | Update resource |
| DELETE | `/api/resource/:id` | Delete resource |

</details>

---

## Project Structure

```
.
├── [folder]/           # Description
├── src/                # Source code files
├── tests/              # Test files
├── docs/               # Documentation files
└── README.md
```

---

## Contributing

1. Create a feature branch (`git checkout -b feature/amazing-feature`)
2. Commit your changes (`git commit -m 'Add amazing feature'`)
3. Push to the branch (`git push origin feature/amazing-feature`)
4. Open a Pull Request

### Branch Naming

- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring

### Commit Messages

Use clear, descriptive commit messages:
- `Add user authentication endpoint`
- `Fix database connection timeout issue`
- `Update README with setup instructions`

---

## Acknowledgments

- [Resource/Library/Person]
- [Resource/Library/Person]

---

## License

This project is licensed under the <FILL IN> License - see the [LICENSE](LICENSE) file for details.

---

## What's next in CMPE 195B
During CMPE 195B, the team plans to move to fully implementing our theories and software, and start testing in full with the hardware. 
The following is what the team plans to achieve:
- Integrating the microphone, signal processing, controller, motor driver, and GUI into one reliable system
- Configuring the planned stepper motors to turn the pegs without harming the instrument
- Testing the six target frequencies with background noise
- Improving the adjustable attachment so that it can work on every guitar and their pegs
- Adding safety limits, an emergency stop, and conservative motor-control behavior
- Evaluating audio or vibration feedback in order to be accessible to user who are visually impared
- Testing the device with users who have different hand-mobility needs
- If time permits, explore different tunings and expand onto other instruments, such as bass guitars

*CMPE 195A/B - Senior Design Project | San José State University*
