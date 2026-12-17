% drawSquareTest.m  - one-file hardware check (replaces curriculum Task 3)
% Connects, moves to a square with the marker up, draws it, returns home,
% and prints what to measure so you can check Base, string lengths and
% spool radius in one go.
%
% Needs the curriculum functions initialPosition, xyToRadians and
% moveToRadians on the MATLAB path (they come with the support package).
% Run it from the drawing_robot_matlab folder.

clearvars; close all;

% ---------------- settings (edit these) ----------------
Base      = 1.02;          % m, distance between the two pulleys (measured)
center    = [0.51 0.53];   % m, square center: x right of left pulley, y down
side      = 0.08;          % m, square side length (8 cm)
step      = 0.005;         % m, point spacing along each edge (straighter lines)
ipAddress = '';            % '' = USB / last saved setup; WiFi: '172.20.10.2'
pidGains  = [0.18 0.0 0.01];   % curriculum default - keep fixed
marker    = 'Left';        % which marker draws: 'Left' or 'Right' (Task 1 servo values)
autoRun   = true;          % true = no stops (servo lifts the pen); false = Enter at each step
LeftMarkerDefault = 0.05;  % used only if ServoPositions.mat is missing
NoMarkerDefault   = 0.25;
% --------------------------------------------------------

for f = {'homePosition', 'xyToRadians', 'moveToRadians'}
    if exist(f{1}, 'file') ~= 2
        error('Curriculum function %s not found on the MATLAB path.', f{1});
    end
end
save RobotGeometry.mat Base          % keep the saved geometry in sync

% --- Square corners, then extra points along each edge ------------------
h = side / 2;
corners = [center(1)-h center(2)-h;
           center(1)+h center(2)-h;
           center(1)+h center(2)+h;
           center(1)-h center(2)+h;
           center(1)-h center(2)-h];
xy = corners(1, :);
for k = 1:4
    p0 = corners(k, :);
    p1 = corners(k + 1, :);
    n = max(1, ceil(norm(p1 - p0) / step));
    t = (1:n)' / n;
    xy = [xy; p0 + t .* (p1 - p0)]; %#ok<AGROW>
end

xy(:,1) = center(1) + (xy(:,1) - center(1)) * drawCorrection();   % calibrated width fix

if isfile('WhiteboardLimits.mat')
    W = load('WhiteboardLimits.mat', 'xLim', 'yLim');
    inside = all(xy(:,1) >= W.xLim(1) & xy(:,1) <= W.xLim(2) & ...
                 xy(:,2) >= W.yLim(1) & xy(:,2) <= W.yLim(2));
    if ~inside
        warning('Square leaves the drawable region (x %.2f-%.2f, y %.2f-%.2f m).', ...
                W.xLim, W.yLim);
    end
end

% --- Home string lengths (dialog) and target angles ---------------------
Z_i = homePosition();                % saved HOME lengths (Enter) or measure new
thetaGeom = xyToRadians(xy, Z_i, Base);    % + = let thread out (geometry)
theta = thetaGeom .* threadSign();          % motor command, fixed for spool winding

% --- Safety check before anything moves -----------------------------------
r_spool = 0.0045;                    % m, same value xyToRadians uses
L_arm   = 0.075;                     % m, initialPosition adds this to each measured thread
fprintf('\nMeasured threads L1 = %.3f, L2 = %.3f m  ->  +7.5 cm arm  ->  Z1 = %.3f, Z2 = %.3f m\n', ...
        Z_i - L_arm, Z_i);
if any(Z_i > 2) || any(Z_i < 0.1)
    error('Home lengths must be in METERS (e.g. 0.60, not 60). Stopped before moving.');
end
maxString = max(abs(thetaGeom(:))) * r_spool;      % largest thread change (m)
if maxString > 0.30
    error(['This path would change a thread by %.2f m - far too much. ' ...
           'Check Base and the home lengths. Stopped before moving.'], maxString);
end
dFirst = thetaGeom(1, :) * r_spool * 100;          % cm of thread at the first corner
fprintf('First move: LEFT thread %+.1f cm, RIGHT thread %+.1f cm (+ = let out).\n', dFirst);
fprintf('Watch the spools: if a thread moves the opposite way or keeps going, cut power.\n');
if ~autoRun, input('Press Enter to start moving (Ctrl+C to cancel)... ', 's'); end

% --- Hardware ------------------------------------------------------------
if isempty(ipAddress)
    a = arduino;
else
    a = arduino(ipAddress, 'Nano33IoT', 9500);
end
carrier = motorCarrier(a);
s = servo(carrier, 3);
pidML = pidMotor(carrier, 2, 'position', 3, pidGains);
pidMR = pidMotor(carrier, 1, 'position', 3, pidGains);

if isfile('ServoPositions.mat')
    S = load('ServoPositions.mat');
    LeftMarker = S.([marker 'Marker']);   % pen-down value for the chosen marker
    NoMarker   = S.NoMarker;
else
    warning(['ServoPositions.mat not found - using default servo values. ' ...
             'If the marker does not touch, redo the Task 1 servo step.']);
    LeftMarker = LeftMarkerDefault;
    NoMarker   = NoMarkerDefault;
end

% --- Move to the first corner (marker up) --------------------------------
writePosition(s, NoMarker);
fprintf('\nMoving to the first corner (%.3f, %.3f) m with the marker up...\n', xy(1, :));
moveToRadians(theta(1, :), pidML, pidMR);

Zc = [hypot(xy(1,1), xy(1,2)), hypot(Base - xy(1,1), xy(1,2))];
fprintf('CHECK: measured threads here should be about L1 = %.3f m, L2 = %.3f m (tape, pulley to spool)\n', Zc - L_arm);
if ~autoRun, input('Measure if you want. Pen taped on? Make it touch the board now, then press Enter to draw... ', 's'); end

% --- Draw -----------------------------------------------------------------
servoRamp(s, NoMarker, LeftMarker);   % slow pen-down
pause(0.5);
tDraw = tic;
moveToRadians(theta, pidML, pidMR);
drawTime = toc(tDraw);
writePosition(s, NoMarker);   % pen-up (fast is fine)

fprintf('\nDrew the square in %.1f s (%d points).\n', drawTime, size(xy, 1));
fprintf('CHECK: measure the sides with a ruler - each should be %.1f cm (xScale = %.3f).\n', 100 * side, drawCorrection());
fprintf('       All sides ~X%% short/long together -> spool radius is off by ~X%%.\n');

% --- Return home ------------------------------------------------------------
if ~autoRun, input('Done drawing. Lift the pen off the board (or remove it), then press Enter to return home... ', 's'); end
disp('Returning home...');
moveToRadians([0 0], pidML, pidMR);
clear a carrier s pidML pidMR
disp('Done.');
