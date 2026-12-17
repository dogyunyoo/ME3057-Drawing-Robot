% markerTest.m - check / tune the pen-down servo value. Motors do NOT move.
% Lowers the chosen marker so you can see if it touches the board, lets you
% try other values (0 to 1), and saves the one you keep to ServoPositions.mat.
clear all
a = arduino;
carrier = motorCarrier(a);
s = servo(carrier, 3);
S = load('ServoPositions.mat');
if ~isfield(S, 'RightMarker'), S.RightMarker = NaN; end
fprintf('Saved: LeftMarker = %.3f, RightMarker = %.3f, NoMarker = %.3f\n', ...
        S.LeftMarker, S.RightMarker, S.NoMarker);
side = input('Which marker draws (the black one)? L or R: ', 's');
if strcmpi(side, 'R'), f = 'RightMarker'; else, f = 'LeftMarker'; end
v = S.(f);
if isnan(v), v = 0.5; end
while true
    writePosition(s, v);
    fprintf('%s = %.3f  -> the pen should press lightly on the board now\n', f, v);
    r = input('Enter = keep & save | a number (0-1) = try it | q = quit: ', 's');
    if isempty(r)
        S.(f) = v;
        LeftMarker = S.LeftMarker; RightMarker = S.RightMarker; NoMarker = S.NoMarker;
        save ServoPositions.mat LeftMarker RightMarker NoMarker
        fprintf('Saved %s = %.3f\n', f, v);
        break
    elseif strcmpi(r, 'q')
        break
    else
        v = min(max(str2double(r), 0), 1);
    end
end
writePosition(s, S.NoMarker);
clear a carrier s
fprintf('Set  marker = ''%s'';  at the top of drawSquareTest.m and runExperiment.m\n', f(1:end-6));
