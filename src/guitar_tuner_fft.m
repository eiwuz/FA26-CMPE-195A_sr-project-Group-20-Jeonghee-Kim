clc;
clear;
close all;

%% Settings
Fs = 44100;

stringNames = ["E2", "A2", "D3", "G3", "B3", "E4"];
targetFreqs = [82.41, 110.00, 146.83, 196.00, 246.94, 329.63]; 

%% Start microphone
rec = audiorecorder(Fs, 16, 1);

disp('Pluck one string at a time.');

record(rec);

%% Create live graph
figure;

while true

    pause(0.2);

    %% Get microphone audio
    audio = getaudiodata(rec);

    if length(audio) < Fs
        continue;
    end

    % Use newest 1 second
    audio = audio(end-Fs+1:end);

    % Remove DC offset
    audio = audio - mean(audio);

    %% Ignore quiet input
    if max(abs(audio)) < 0.01
        fprintf('\rWaiting for sound...                         ');
        continue;
    end

    %% FFT
    N = length(audio);

    Y = abs(fft(audio));

    % Positive frequencies only
    Y = Y(1:floor(N/2));

    frequency = (0:length(Y)-1) * Fs / N;

    %% Check harmonics for each guitar string
    scores = zeros(1,6);

    for s = 1:6

        f0 = targetFreqs(s);

        harmonics = [f0, 2*f0, 3*f0, 4*f0];
        weights = [1.0, 0.7, 0.5, 0.3];

        for h = 1:length(harmonics)

            freqToCheck = harmonics(h);

            if freqToCheck > 1000
                continue;
            end

            [~, index] = min(abs(frequency - freqToCheck));

            scores(s) = scores(s) + Y(index) * weights(h);

        end
    end

    %% Find detected string
    [~, stringIndex] = max(scores);

    detectedString = stringNames(stringIndex);
    targetFrequency = targetFreqs(stringIndex);

    %% Find frequency near that string
    searchRange = frequency > targetFrequency - 15 & ...
                  frequency < targetFrequency + 15;

    localFreq = frequency(searchRange);
    localMagnitude = Y(searchRange);

    [~, peakIndex] = max(localMagnitude);

    detectedFreq = localFreq(peakIndex);

    %% Sharp / Flat / In Tune
    difference = detectedFreq - targetFrequency;

    if abs(difference) <= 1

        status = "IN TUNE";

    elseif difference < 0

        status = "FLAT - TIGHTEN";

    else

        status = "SHARP - LOOSEN";

    end

    %% Print result
    fprintf('\rString: %s | %.2f Hz | Target: %.2f Hz | %s       ', ...
        detectedString, detectedFreq, targetFrequency, status);

    %% LIVE FREQUENCY GRAPH
    graphRange = frequency >= 60 & frequency <= 1000;

    plot(frequency(graphRange), Y(graphRange));

    xlabel('Frequency (Hz)');
    ylabel('Magnitude');
    title(sprintf('%s | %.2f Hz | Target %.2f Hz | %s', ...
        detectedString, detectedFreq, targetFrequency, status));

    xlim([60 1000]);
    grid on;

    drawnow;

end
