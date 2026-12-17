% wiringCheck.m - safe check of the motor wiring (no position control)
% Each motor runs for 0.4 s one way and 0.4 s back, at a fixed speed.
% It always stops by itself, so it cannot run away.
%
% Expected for the position control (PID) to work - learned from our tests:
%   +speed must make the motor's OWN encoder count POSITIVE, on BOTH motors.
%   (Right motor: negative -> PID ran away; positive -> PID stopped on target.
%    Left motor: negative -> PID ran away in threadTest.)

clear all
a = arduino;
carrier = motorCarrier(a);
enc1 = rotaryEncoder(carrier, 1);
enc2 = rotaryEncoder(carrier, 2);
mL = dcmotor(carrier, 2);
mR = dcmotor(carrier, 1);
spd = 0.4;  dt = 0.4;

% ---- left motor ----
resetCount(enc1); resetCount(enc2);
mL.Speed = spd;  start(mL); pause(dt); stop(mL);
own = readCount(enc2); other = readCount(enc1);
fprintf('LEFT : encoder 2 = %6d   encoder 1 = %6d\n', own, other);
pause(0.5);
mL.Speed = -spd; start(mL); pause(dt); stop(mL);
if abs(own) < 200
    disp('  LEFT motor barely moved -> check battery / M2 wires.');
elseif abs(other) > 100
    disp('  Wrong encoder counted -> encoder cables are swapped.');
elseif own > 0
    disp('  LEFT OK');
else
    disp('  LEFT reversed -> swap the LEFT motor red/black wires (M2).');
end

pause(0.5);
% ---- right motor ----
resetCount(enc1); resetCount(enc2);
mR.Speed = spd;  start(mR); pause(dt); stop(mR);
own = readCount(enc1); other = readCount(enc2);
fprintf('RIGHT: encoder 1 = %6d   encoder 2 = %6d\n', own, other);
pause(0.5);
mR.Speed = -spd; start(mR); pause(dt); stop(mR);
if abs(own) < 200
    disp('  RIGHT motor barely moved -> check battery / M1 wires.');
elseif abs(other) > 100
    disp('  Wrong encoder counted -> encoder cables are swapped.');
elseif own > 0
    disp('  RIGHT OK');
else
    disp('  RIGHT reversed -> swap the RIGHT motor red/black wires (M1).');
end

clear a carrier enc1 enc2 mL mR
