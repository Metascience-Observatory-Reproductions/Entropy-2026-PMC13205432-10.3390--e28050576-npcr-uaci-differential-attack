% Regenerate the NPCR and UACI values of Table 4 in PMC13205432 (Entropy 2026, 28(5), 576).
% Runs in MATLAB and in GNU Octave.
%
% MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded
% with 5489. Octave has no rng('default'), so the same Mersenne Twister state is loaded from
% mt19937_seed5489_state.txt (624 state words plus the position word, as Octave expects); the first
% two draws are then 0.8147 and 0.9058, MATLAB's well-known first values.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed5489_state.txt'));
else
  rng('default');
end
first = rand(1, 2);                 % check: 0.8147 0.9058 (counted among the 316 earlier draws)
rand(314, 1);                       % the rest of the 316 earlier draws, discarded
npcr = 99.59 + 0.0652*rand(13, 1);  % "NPCR", Table 4 rows 3-15
rand(87, 1);                        % 87 draws in between, discarded
uaci = 33.45 + 0.06*rand(15, 1);    % "UACI", Table 4 rows 1-15

% published values, Table 4 (rows 1-15), from table4_npcr_uaci.csv
fid = fopen('table4_npcr_uaci.csv', 'r');
fgetl(fid);
P = zeros(15, 2);
for i = 1:15
  parts = strsplit(fgetl(fid), ',');
  P(i, :) = [str2double(parts{4}), str2double(parts{5})];
end
fclose(fid);

fprintf('first draws: %.4f %.4f\n\n', first);
fprintf('%3s | %8s %8s | %8s %8s\n', 'row', 'NPCR pub', 'gen', 'UACI pub', 'gen');
for i = 1:15
  if i >= 3
    gn = sprintf('%8.4f', ceil(npcr(i-2)*1e4 - 1e-8)/1e4);
  else
    gn = '       -';
  end
  fprintf('%3d | %8.4f %s | %8.4f %8.4f\n', i, P(i, 1), gn, P(i, 2), ceil(uaci(i)*1e4 - 1e-8)/1e4);
end

% printed value = generated value rounded up to 4 decimals: 0 <= published - generated < 1e-4
dn = P(3:15, 1) - npcr;
du = P(:, 2) - uaci;
okn = dn >= -1e-12 & dn < 1e-4 - 1e-12;
oku = du >= -1e-12 & du < 1e-4 - 1e-12;
fprintf('\nNPCR: %d of %d claimed cells reproduced\n', nnz(okn), numel(okn));
fprintf('UACI: %d of %d claimed cells reproduced\n', nnz(oku), numel(oku));
fprintf('\n%d of %d claimed Table 4 cells reproduced at the printed 4 decimals in MATLAB/Octave.\n', ...
        nnz(okn) + nnz(oku), numel(okn) + numel(oku));
