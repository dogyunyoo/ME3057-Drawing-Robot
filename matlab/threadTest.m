% threadTest.m - check that "let out" really lets the thread out on each side
% Uses threadSign.m, the same fix drawSquareTest and drawDigitsTrial use.
clear all
a = arduino;
carrier = motorCarrier(a);
pidML = pidMotor(carrier, 2, 'position', 3, [0.18 0 0.01]);
pidMR = pidMotor(carrier, 1, 'position', 3, [0.18 0 0.01]);
sgn = threadSign();
fprintf('threadSign = [%d %d]\n', sgn);

input('1) LEFT thread should LET OUT (spool ~2 cm, robot side ~1 cm). Press Enter ', 's');
moveToRadians([5 0] .* sgn, pidML, pidMR);

input('2) RIGHT thread should LET OUT (spool ~2 cm, robot side ~1 cm). Press Enter ', 's');
moveToRadians([5 5] .* sgn, pidML, pidMR);

input('3) Both threads go back in. Press Enter ', 's');
moveToRadians([0 0], pidML, pidMR);

clear a carrier pidML pidMR
disp('Done. If a side took thread IN at step 1 or 2, flip its sign in threadSign.m')
