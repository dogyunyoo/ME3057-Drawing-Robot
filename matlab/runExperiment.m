% main coding
% Runs the trials listed in a run-order CSV, one by one, and logs each
% trial to trial_log.csv. Saves each trial's commanded path to paths/.
%
% BEFORE RUNNING
%   1. Hang the robot at the marked HOME position on the board.
%   2. Make sure WhiteboardLimits.mat, RobotGeometry.mat, ServoPositions.mat
%      (curriculum Tasks 1-4) and DigitSegments.mat are in this folder.
%   3. Do NOT clear the motor objects between trials: theta = 0 means
%      "home" only for the connection made below. If MATLAB disconnects,
%      put the robot back at HOME and run this script again (set startRow).

clearvars; close all;

% ---------------- settings ----------------

orderFile = 'run_order.csv';      % or 'run_order_pilot.csv'
startRow  = 1;                    % change to resume after a crash
endRow    = Inf;                   % last row to run (Inf = to the end)
fraction  = 1.05;                  % fixed for ALL trials (sets digit size)
logFile   = 'trial_log.csv';
pidGains  = [0.18 0.0 0.01];      % curriculum default, fixed (controlled)
marker    = 'Left';              % which marker draws: 'Left' or 'Right'
% -------------------------------------------

if ~isfolder('paths'), mkdir('paths'); end
order = readtable(orderFile, 'TextType', 'string');
load DigitSegments.mat segmentsPix xLimPix yLimPix

% Initial string lengths at HOME (curriculum Section 4.2 dialog)
Z_i = homePosition();      % saved HOME lengths (Enter) or measure new

% Connect once and keep the connection for the whole session
a = arduino;
carrier = motorCarrier(a);
hw.s     = servo(carrier, 3);
hw.pidML = pidMotor(carrier, 2, 'position', 3, pidGains);
hw.pidMR = pidMotor(carrier, 1, 'position', 3, pidGains);
S = load('ServoPositions.mat');
hw.LeftMarker = S.([marker 'Marker']);   % pen-down value of the chosen marker
hw.NoMarker   = S.NoMarker;
writePosition(hw.s, hw.NoMarker);

for k = startRow:min(endRow, height(order))
    r  = order.radius_mm(k);
    id = char(order.trialID(k));

    % attempt number (re-runs of invalid trials get attempt 2, 3, ...)
    attempt = 1;
    if isfile(logFile)
        L = readtable(logFile, 'TextType', 'string');
        attempt = 1 + sum(L.trialID == id);
    end
    photoName = id;
    if attempt > 1, photoName = sprintf('%s_A%d', id, attempt); end

    fprintf('\n=== Row %d/%d: %s (radius %d mm, attempt %d) ===\n', ...
            k, height(order), id, r, attempt);
    disp('Board erased? Robot at HOME? Camera untouched?');
    input('Press Enter to start drawing...', 's');

    res = drawDigitsTrial(hw, segmentsPix, xLimPix, yLimPix, Z_i, r, fraction);

    fprintf('>> Take the photo now and name it  %s.jpg\n', photoName);
    valid  = input('Valid trial? 1 = yes, 0 = no (see invalid-trial criteria): ');
    notes  = input('Notes (Enter for none): ', 's');

    row = table(string(datetime('now', 'Format', 'yyyy-MM-dd HH:mm:ss')), ...
        order.trial(k), order.block(k), string(id), attempt, r, fraction, ...
        res.nPoints, res.totalTime_s, res.inkTime_s, ...
        valid, string(photoName), string(notes), ...
        'VariableNames', {'timestamp', 'trial', 'block', 'trialID', 'attempt', ...
        'radius_mm', 'fraction', 'nPoints', 'totalTime_s', 'inkTime_s', ...
        'valid', 'photo', 'notes'});
    if isfile(logFile)
        writetable(row, logFile, 'WriteMode', 'append');
    else
        writetable(row, logFile);
    end

    segmentsMeters = res.segmentsMeters; %#ok<NASGU>
    save(fullfile('paths', [photoName '_path.mat']), 'segmentsMeters', ...
         'r', 'fraction', 'Z_i');

    if valid == 0
        disp('Marked invalid. Re-run this row later (set startRow) - it will be logged as a new attempt.');
    end
end

writePosition(hw.s, hw.NoMarker);
disp('All rows done. Upload trial_log.csv, paths/ and the photos to the shared folder.');
