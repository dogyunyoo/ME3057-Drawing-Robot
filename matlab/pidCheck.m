% pidCheck.m - does each motor's position control stop on target?
% Run ONLY after wiringCheck says LEFT OK and RIGHT OK.
% Small target (about 0.9 cm of thread), 2 s per motor, then it holds.
% Unhook the robot or hold it while this runs. If an angle keeps growing
% the wrong way, unplug USB and switch the battery off.
clear all
a = arduino;
carrier = motorCarrier(a);
pidML = pidMotor(carrier, 2, 'position', 3, [0.18 0 0.01]);
pidMR = pidMotor(carrier, 1, 'position', 3, [0.18 0 0.01]);
names = {'LEFT', 'RIGHT'};
pids  = {pidML, pidMR};
for m = 1:2
    p = pids{m};
    writeAngularPosition(p, 200, 'abs');
    for k = 1:8
        ang = readAngularPosition(p);
        fprintf('%s  %4.2f s  angle = %8.1f\n', names{m}, k*0.25, ang);
        if abs(ang) > 600
            error('%s is RUNNING AWAY - unplug USB and switch the battery off NOW.', names{m});
        end
        pause(0.25);
    end
    writeAngularPosition(p, readAngularPosition(p), 'abs');
    ang_end = ang;
    if abs(ang - 200) < 60
        fprintf('  %s PID OK (stopped near 200)\n\n', names{m});
    else
        fprintf('  %s PID NOT OK (ran away) -> swap that motor''s red/black\n\n', names{m});
    end
    writeAngularPosition(p, 0, 'abs');      % go back to where it started
    pause(1.5);
end
clear a carrier pidML pidMR p pids
