function Z_i = homePosition()
% homePosition  Home string lengths, saved once and reused.
%   Replaces the curriculum's initialPosition dialog. The first time (or
%   when you answer 'n') it asks for L1 and L2 in meters and saves them to
%   HomeLengths.mat. After that, press Enter to reuse the saved values.
%   Only reuse them if the robot is really at the HOME tape mark: every
%   script here returns the robot home when it finishes normally. After a
%   crash, unplugging, or wiringCheck, put it back at the mark or measure again.
%   L1/L2 = tape measure, pulley to spool. Z = L + 7.5 cm arm (as the curriculum).
L_arm = 0.075;
if isfile('HomeLengths.mat')
    S = load('HomeLengths.mat', 'L1', 'L2');
    r = input(sprintf(['Robot at HOME? Saved L1 = %.3f m, L2 = %.3f m.\n' ...
                       '  Enter = use them, n = measure new: '], S.L1, S.L2), 's');
    if isempty(r)
        Z_i = [S.L1 S.L2] + L_arm;
        return
    end
end
str = inputdlg({'L1 (meters)', 'L2 (meters)'}, 'HOME string lengths', [1 50]);
L1 = str2double(str{1});
L2 = str2double(str{2});
if any(isnan([L1 L2])) || any([L1 L2] > 2) || any([L1 L2] < 0.1)
    error('Enter L1 and L2 in METERS (e.g. 0.62).');
end
save HomeLengths.mat L1 L2
fprintf('Saved HOME lengths L1 = %.3f m, L2 = %.3f m\n', L1, L2);
Z_i = [L1 L2] + L_arm;
end
