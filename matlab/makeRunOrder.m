function T = makeRunOrder(radii_mm, nRepeats, seed, outFile)
% makeRunOrder  Block-randomized trial order, made BEFORE the lab.
%   Each block runs every radius once, in a new random order.
%
%   makeRunOrder([2 4 8 16], 3, 3057, 'run_order.csv')   % main experiment
%   makeRunOrder([2 16], 1, 1, 'run_order_pilot.csv')    % pilot

if nargin < 1, radii_mm = [2 4 8 16]; end
if nargin < 2, nRepeats = 3; end
if nargin < 3, seed = 3057; end
if nargin < 4, outFile = 'run_order.csv'; end

rng(seed);                      % fixed seed -> order is reproducible
nR = numel(radii_mm);
block = zeros(nR * nRepeats, 1);
radius_mm = zeros(nR * nRepeats, 1);
row = 0;
for b = 1:nRepeats
    perm = radii_mm(randperm(nR));
    for k = 1:nR
        row = row + 1;
        block(row) = b;
        radius_mm(row) = perm(k);
    end
end

trial = (1:row)';
trialID = arrayfun(@(r, b) sprintf('R%02d_T%d', r, b), radius_mm, block, ...
                   'UniformOutput', false);
T = table(trial, block, radius_mm, trialID);
writetable(T, outFile);
disp(T);
fprintf('Saved %s (seed %d)\n', outFile, seed);
end
