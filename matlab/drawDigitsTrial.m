function res = drawDigitsTrial(hw, segmentsPix, xLimPix, yLimPix, Z_i, radius_mm, fraction)
% drawDigitsTrial  Draw the digit set once at a given radius and time it.
% Based on drawImageFromPix() from the Arduino Engineering Kit Drawing
% Robot curriculum (Section 4.5), changed so that:
%   - radius is an input (curriculum hard-codes 2 mm)
%   - the hardware connection is passed in and kept between trials
%   - drawing time is measured and returned
%   - the robot returns to its home position at the end
%
% TIME DEFINITIONS
%   totalTime : starts after the marker is lowered at the first point,
%               stops when the last move command of the last digit ends
%               (includes moving between digits and servo up/down)
%   inkTime   : sum of time spent drawing with the marker down only

load WhiteboardLimits.mat xLim yLim
load RobotGeometry.mat Base

servoSettle = 0.5;   % s, wait after lowering marker (same every trial)

% --- Build the path for this radius -------------------------------------
segM = transformPixelsToMeters(segmentsPix, xLim, yLim, xLimPix, yLimPix, fraction);
cx = mean(xLim);                       % scale widths about the drawing area center
for ii = 1:numel(segM)
    segM{ii}(:,1) = cx + (segM{ii}(:,1) - cx) * drawCorrection();   % calibrated width fix
end
nSeg = numel(segM);
segTheta = cell(size(segM));
nPoints = 0;
for ii = 1:nSeg
    segM{ii} = reduceSegment(segM{ii}, radius_mm / 1000);
    nPoints = nPoints + size(segM{ii}, 1);
    segTheta{ii} = xyToRadians(segM{ii}, Z_i, Base) .* threadSign();   % spool winding fix
end

% --- Draw ----------------------------------------------------------------
writePosition(hw.s, hw.NoMarker);
moveToRadians(segTheta{1}(1, :), hw.pidML, hw.pidMR);   % travel to start (not timed)
servoRamp(hw.s, hw.NoMarker, hw.LeftMarker);   % slow pen-down
pause(servoSettle);

tStart = tic;
inkTime = 0;
totalTime = NaN;
for ii = 1:nSeg
    thetaList = segTheta{ii};
    if ii > 1
        moveToRadians(thetaList(1, :), hw.pidML, hw.pidMR);   % pen-up travel
        servoRamp(hw.s, hw.NoMarker, hw.LeftMarker);   % slow pen-down
        pause(servoSettle);
    end
    tSeg = tic;
    moveToRadians(thetaList, hw.pidML, hw.pidMR);            % pen-down drawing
    inkTime = inkTime + toc(tSeg);
    if ii == nSeg
        totalTime = toc(tStart);
    end
    writePosition(hw.s, hw.NoMarker);   % pen-up (fast is fine)
end

% --- Return home (theta = 0 is where the pidMotor objects were created) --
moveToRadians([0 0], hw.pidML, hw.pidMR);

res = struct('radius_mm', radius_mm, 'fraction', fraction, ...
             'nSegments', nSeg, 'nPoints', nPoints, ...
             'totalTime_s', totalTime, 'inkTime_s', inkTime, ...
             'segmentsMeters', {segM});
fprintf('radius %2d mm | %4d points | total %.1f s | ink %.1f s\n', ...
        radius_mm, nPoints, totalTime, inkTime);
end
