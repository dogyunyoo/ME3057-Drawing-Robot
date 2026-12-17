% stopRobot.m - run in the Command Window right after pressing Ctrl+C.
% Tells both motors to hold where they are now. This works when the
% position control is healthy. If a motor is RUNNING AWAY (wiring
% reversed), holding does not help: unplug USB and switch the battery off.
if exist('hw', 'var') && isfield(hw, 'pidML')     % runExperiment
    pidML = hw.pidML; pidMR = hw.pidMR;
end
if exist('pidML', 'var') && exist('pidMR', 'var')
    writeAngularPosition(pidML, readAngularPosition(pidML), 'abs');
    writeAngularPosition(pidMR, readAngularPosition(pidMR), 'abs');
    disp('Holding both motors at their current position.');
else
    disp('No motor objects in the workspace - unplug USB and switch the battery off.');
end
