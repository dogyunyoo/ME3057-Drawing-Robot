function servoRamp(s, fromPos, toPos, rampTime)
% servoRamp  Move the marker servo slowly from fromPos to toPos.
%   A sudden jump pushes the marker into the board and kicks the robot off
%   the wall. Stepping in small increments lets the marker touch gently.
%   rampTime (s) = total time of the move. Default 0.6 s.
if nargin < 4, rampTime = 0.6; end
nSteps = 15;
for p = linspace(fromPos, toPos, nSteps)
    writePosition(s, p);
    pause(rampTime / nSteps);
end
end
