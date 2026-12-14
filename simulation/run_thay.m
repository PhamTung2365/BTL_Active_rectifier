%% THU NGHIEM "THEO CONG THUC CUA THAY" (mo hinh lien tuc AR_cont.slx)
%  - Tu DC theo file Filter_design_1phase.xlsx: C = P/(4 f (Udc^2 - (Udc(1-eps))^2)), eps = 2 % -> 1578 uF
%  - PI ap: cung cong thuc gan cuc (xi = 0,707, fn = 4,5 Hz) nhung tinh lai voi C moi -> Kp, Ki giam theo C
%  - PR ly tuong: bo w_rc -> G = Kp + Kr s/(s^2 + w0^2) (cung Kr = 4461); khau khu hai cung ly tuong: Kr/k s/(s^2+(k w0)^2)
%  Kich ban: (1) nhay tai 50<->100 % + nghich luu, (2) luoi co hai 3/5/7, (3) luoi 220->242->198 V, (4) tan so 50->50,5->49,5 Hz
%  Ket qua: results_thay_<C uF>.txt/.mat
%  Chay: matlab -batch "cd simulation; run_thay"  hoac  run_thay(1800, {'tai'})
function run_thay(C_uF, which)
% C_uF: tu DC (uF), mac dinh theo cong thuc cua thay (1578 uF); which: danh sach kich ban (mac dinh tat ca)
here = fileparts(mfilename('fullpath'));  cd(here);
build_model('cont');
C_thay = 2000/(4*50*(400^2 - (400*0.98)^2));            % 1578 uF
if nargin >= 1 && ~isempty(C_uF), C_thay = C_uF*1e-6; end
wrc_0  = 1e-9;                                           % "bo w_rc": 1e-9 rad/s (khoi Transfer Fcn van dung duoc, coi nhu = 0)

sc = {
  'tai',  struct('t_rev', 1.3, 'I_rev', -5, 't_end', 1.8)
  'hai',  struct('h', [0.05 0.04 0.03])
  'volt', struct('t_up', 0.2, 't_down', 99, 't_U1', 0.5, 'dU1', 0.10, 't_U2', 0.9, 'dU2', -0.20)
  'freq', struct('t_up', 0.2, 't_down', 99, 't_f1', 0.5, 'df1', 0.5, 't_f2', 0.9, 'df2', -1.0)};
if nargin >= 2, sc = sc(ismember(sc(:, 1), which), :); end
tag = sprintf('%.0f', C_thay*1e6);
fid = fopen(fullfile(here, ['results_thay_' tag '.txt']), 'w', 'n', 'UTF-8');
p = @(varargin) fprintf(fid, varargin{:});
p('THU NGHIEM THEO CONG THUC CUA THAY: C = %.0f uF, PR ly tuong (w_rc = 0), PI gan cuc xi = 0,707, fn = 4,5 Hz - %s\n', ...
  C_thay*1e6, datestr(now, 'yyyy-mm-dd HH:MM'));
R = struct();
for j = 1:size(sc, 1)
    [S, prm] = simc(C_thay, wrc_0, sc{j, 2});
    R.(sc{j, 1}) = report(sc{j, 1}, S, prm, p);
end
fclose(fid);
save(fullfile(here, ['results_thay_' tag '.mat']), 'R');
type(fullfile(here, ['results_thay_' tag '.txt']));
end

function [S, prm] = simc(C_new, wrc_new, o)
run('params_sim.m');
% --- tu DC + PI ap tinh lai theo C moi (cung cong thuc gan cuc) ---
C = C_new;  Kv_s = (Vm/2)/(C*Vdc);
Kp_v = 2*xi_v*(2*pi*fn_v)/Kv_s;  Ki_v = (2*pi*fn_v)^2/Kv_s;
% --- PR ly tuong: giu Kr = 2 K_ir w_rc = 4461, bo w_rc ---
wrc = wrc_new;
num_PRc = [Kp_i, 2*wrc*Kp_i + Kr_i, Kp_i*w0^2];  den_PRc = [1, 2*wrc, w0^2];
K_hc = (Kr_i/(2*wrc))./H_hc;                      % 2 K_hc w_rc = Kr/k
h3 = 0; h5 = 0; h7 = 0; sw_notch = 0; sw_ff = 0;
for f = fieldnames(o)'
    v = o.(f{1});
    if strcmp(f{1}, 'h'), h3 = v(1); h5 = v(2); h7 = v(3); else, eval([f{1} ' = v;']); end
end
dsp_par;
tic; out = sim('AR_cont', 'StopTime', 't_end', 'SrcWorkspace', 'current'); tsim = toc;
d = out.simlog;
S.t = d(:,1); S.e = d(:,2); S.is = d(:,3); S.ir = d(:,4); S.vdc = d(:,5); S.vr = d(:,6); S.Im = d(:,7);
prm = struct('C', C, 'Kp_v', Kp_v, 'Ki_v', Ki_v, 'wrc', wrc, 'tsim', tsim, 't_en', t_en, 't_up', t_up, 't_down', t_down, ...
             't_rev', t_rev, 't_end', t_end, 't_U1', t_U1, 't_U2', t_U2, 't_f1', t_f1, 't_f2', t_f2, ...
             'f1', f_grid + df1, 'f2', f_grid + df1 + df2, 'Vdc', Vdc, 'Ts_log', Ts_log, 'I_R', 2*P/Vm);
end

function M = report(name, S, q, p)
p('\n=== %s ===  C = %.0f uF, Kp_v = %.4f, Ki_v = %.3f, w_rc = %g, mo phong %.0f s\n', name, q.C*1e6, q.Kp_v, q.Ki_v, q.wrc, q.tsim);
vf = movmean(S.vdc, round(0.01/q.Ts_log));
k = S.t >= q.t_en & S.t < q.t_en + 0.05;  M.start_imax = max(abs(S.is(k)));
p('Khoi dong: |i_s|max = %.2f A\n', M.start_imax);
switch name
    case {'tai', 'hai'}
        W = {'50%', q.t_up, 50; '100%', q.t_down, 50};
        if q.t_rev < q.t_end, W(end+1, :) = {'nghich luu', q.t_end, 50}; end
    case 'volt'
        W = {'220 V', q.t_U1, 50; '242 V', q.t_U2, 50; '198 V', q.t_end, 50};
    case 'freq'
        W = {'50 Hz', q.t_f1, 50; sprintf('%.1f Hz', q.f1), q.t_f2, q.f1; sprintf('%.1f Hz', q.f2), q.t_end, q.f2};
end
for j = 1:size(W, 1)
    f1 = W{j, 3};  k = S.t >= W{j, 2} - 5/f1 & S.t < W{j, 2};
    [Hd, I1] = harm(S.is(k), S.t(k), f1, q.I_R);
    r.I1 = I1; r.TDD = sqrt(sum(Hd(2:50).^2)); r.Hd = Hd;
    r.P = mean(S.e(k).*S.is(k)); r.PF = r.P/(rms(S.e(k))*rms(S.is(k)));
    r.Vdc = mean(S.vdc(k)); r.Vpp = max(S.vdc(k)) - min(S.vdc(k));
    hh = 1:50;  lim = 4*(hh < 11) + 2*(hh >= 11 & hh < 17) + 1.5*(hh >= 17 & hh < 23) + 0.6*(hh >= 23 & hh < 35) + 0.3*(hh >= 35);
    odd = mod(hh, 2) == 1 & hh > 1;
    r.ieee = r.TDD < 5 && all(Hd(odd) < lim(odd));
    M.(matlab.lang.makeValidName(W{j, 1})) = r;
    p('[%s] Vdc = %.2f V, gon pp = %.2f V (%.2f %%), I1 = %.2f A, P = %.0f W, PF = %.4f, TDD = %.2f %%, H3/H5/H7 = %.2f/%.2f/%.2f %%, IEEE 1547: %d\n', ...
      W{j, 1}, r.Vdc, r.Vpp, r.Vpp/q.Vdc*100, r.I1, r.P, r.PF, r.TDD, Hd(3), Hd(5), Hd(7), r.ieee);
end
% dap ung dong
ev = {};
switch name
    case {'tai', 'hai'}, ev = {'50->100 %', q.t_up, q.t_down; '100->50 %', q.t_down, min(q.t_rev, q.t_end)};
        if q.t_rev < q.t_end, ev(end+1, :) = {'nghich luu', q.t_rev, q.t_end}; end
    case 'volt', ev = {'220->242 V', q.t_U1, q.t_U2; '242->198 V', q.t_U2, q.t_end};
    case 'freq', ev = {'50->50,5 Hz', q.t_f1, q.t_f2; '50,5->49,5 Hz', q.t_f2, q.t_end};
end
for j = 1:size(ev, 1)
    k = S.t >= ev{j, 2} & S.t < ev{j, 3};
    dv = vf(k) - q.Vdc;  [~, i1] = max(abs(dv));
    kk = find(abs(dv) > 0.01*q.Vdc, 1, 'last');  tk = S.t(k);
    if isempty(kk), ts = 0; elseif kk == numel(tk), ts = NaN; else, ts = tk(kk + 1) - ev{j, 2}; end
    p('%s: lech u_dc lon nhat %+.1f V (%.1f %%), ve +/-1 %% sau %.0f ms, I_m* trong [%.2f, %.2f] A, |i_s|max = %.2f A\n', ...
      ev{j, 1}, dv(i1), abs(dv(i1))/q.Vdc*100, 1e3*ts, min(S.Im(k)), max(S.Im(k)), max(abs(S.is(k))));
    M.ev(j) = struct('name', ev{j, 1}, 'dv', dv(i1), 'ts', ts);
end
end

function [Hd, I1] = harm(x, t, f1, I_R)
% chuoi Fourier tren dung 5 chu ky (tan so f1), % so voi dong dinh muc
H = zeros(1, 50);  T = t(end) - t(1) + (t(2) - t(1));
for h = 1:50
    H(h) = abs(2/T*sum(x(:).*exp(-1j*2*pi*h*f1*t(:)))*(t(2) - t(1)));
end
I1 = H(1);  Hd = 100*H/I_R;
end
