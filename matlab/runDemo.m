% runDemo.m - draw the digits 0 to 9 once (classroom demo, no data logging)
%
% BEFORE RUNNING (see DEMO_GUIDE.md for details)
%   1. Battery switched ON and charged (the motors and servo run only on the
%      battery; USB alone powers the board but nothing moves).
%   2. Robot hanging at the HOME tape mark, marker cap off.
%   3. MATLAB current folder = this "matlab" folder, and the Drawing Robot
%      curriculum folder (Arduino Engineering Kit Rev2) on the MATLAB path.
%   4. Board erased inside the drawing area.
%
% You will be asked for the radius (2, 4, 8 or 16 mm; Enter = 4). After each
% drawing you can draw again with another radius, or type q to quit.
%
% STOP AT ANY TIME: press Ctrl+C, then type  stopRobot  in the Command Window.
% If a motor keeps spinning, switch the battery off and unplug USB.

clearvars; close all;

% ---------------- settings ----------------
fraction  = 1.05;   % digit size (1.05 = about 3 cm tall digits)
marker    = 'Left'; % which marker draws: 'Left' or 'Right'
% -------------------------------------------

load DigitSegments.mat segmentsPix xLimPix yLimPix
Z_i = homePosition();          % Enter = reuse saved HOME lengths

a = arduino;
carrier = motorCarrier(a);
hw.s     = servo(carrier, 3);
hw.pidML = pidMotor(carrier, 2, 'position', 3, [0.18 0 0.01]);
hw.pidMR = pidMotor(carrier, 1, 'position', 3, [0.18 0 0.01]);
S = load('ServoPositions.mat');
hw.LeftMarker = S.([marker 'Marker']);
hw.NoMarker   = S.NoMarker;
writePosition(hw.s, hw.NoMarker);

% Draw as many times as you like without reconnecting. q = quit.
fprintf('\nRadius options (mm):  2 = most detail (~3.7 min)   4 = recommended (~2.6 min)\n');
fprintf('                      8 = boxy digits (~1.9 min)   16 = digits fall apart (~1.4 min)\n');
while true
    r = input('\nRadius in mm [Enter = 4, q = quit]: ', 's');
    if strcmpi(strtrim(r), 'q'), break; end
    radius_mm = str2double(r);
    if isempty(r), radius_mm = 4; end
    if isnan(radius_mm) || radius_mm < 1 || radius_mm > 20
        disp('Enter a number between 1 and 20 (tested: 2, 4, 8, 16), or q.'); continue
    end
    est = interp1([2 4 8 16], [222 156 114 87], radius_mm, 'linear', 'extrap');   % measured mean times (s)
    fprintf('Drawing 0-9 at radius %g mm (about %.0f s).\n', radius_mm, est);
    input('Board erased and robot at HOME? Press Enter to start...', 's');
    res = drawDigitsTrial(hw, segmentsPix, xLimPix, yLimPix, Z_i, radius_mm, fraction);
    writePosition(hw.s, hw.NoMarker);
    fprintf('Done: %d points, %.1f s. The robot is back at HOME. Erase the board before the next run.\n', ...
            res.nPoints, res.totalTime_s);
end
writePosition(hw.s, hw.NoMarker);
disp('Demo finished.');
