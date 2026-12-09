function build_model(mode)
%% DUNG MO HINH SIMULINK THEO BO CUC FILE MAU totempole
%  build_model('cont')  -> AR_cont.slx    : bo dieu khien lien tuc (Phan 4)
%  build_model('dsp')   -> AR_digital.slx : bo dieu khien so tren DSP (ADC 12 bit, ngat T_s goi dsp_isr.m, vong ap T_v goi dsp_vloop.m,
%                                            thanh ghi so sanh PWM nap o chu ky sau) (Phan 5)
%  - "H-Bridge"           : mach luc (Specialized Power Systems), van IGBT/diode mac dinh
%                           (tuy chon Vf, ESR tu trong params_sim.m) + nguon luoi co song hai
%  - "AC_DC CONTROLLER"   : PLL, Vctrl (PI ap x sin), Cctrl (PR, dao dau, chia u_dc), PWM don cuc
%                           (thoi gian chet neu t_dead > 0); cong tac sw_notch / sw_ff cho cau truc cai tien
%  - "RESULT"             : Scope + luu du lieu ra workspace (simlog)
%  - powergui (discrete, Ts_sim)
%  Tin hieu giua cac khoi noi bang Goto/From (global) nhu file mau.
if nargin < 1, mode = 'cont'; end
isd = strcmp(mode, 'dsp');
here = fileparts(mfilename('fullpath'));
cd(here);
run('params_sim.m');

if isd, mdl = 'AR_digital'; else, mdl = 'AR_cont'; end
if bdIsLoaded(mdl), close_system(mdl, 0); end
if exist(fullfile(here, [mdl '.slx']), 'file'), delete(fullfile(here, [mdl '.slx'])); end
new_system(mdl);
load_system('simulink'); load_system('spsUniversalBridgeLib');
% bo dieu khien lien tuc can solver ODE buoc co dinh; mach luc van roi rac hoa boi powergui
if isd, solver = 'FixedStepDiscrete'; else, solver = 'ode3'; end
set_param(mdl, 'Solver', solver, 'FixedStep', 'Ts_sim', 'StopTime', 't_end', ...
          'PreLoadFcn', 'run(''params_sim.m'')', 'InitFcn', '');

add_block('spspowerguiLib/powergui', [mdl '/powergui'], 'Position', [30 20 110 60], ...
          'SimulationMode', 'Discrete', 'SampleTime', 'Ts_sim');

hb  = [mdl '/H-Bridge'];
ctl = [mdl '/AC_DC CONTROLLER'];
res = [mdl '/RESULT'];
add_block('built-in/Subsystem', hb,  'Position', [160 20 300 100]);
add_block('built-in/Subsystem', ctl, 'Position', [350 20 490 100]);
add_block('built-in/Subsystem', res, 'Position', [540 20 680 100]);

%% ===================== H-BRIDGE (mach luc) ===========================
% Nguon luoi: e = sqrt(2) U_grid [sin(th) + h3 sin(3th) + h5 sin(5th) + h7 sin(7th)], th = tich phan 2*pi*f(t)
blk(hb, 'Clock', 'simulink/Sources/Clock', [20 40 50 70]);
% Pha luoi lien tuc khi tan so nhay bac (kich ban tan so): f = f_grid + df1 (t > t_f1) + df2 (t > t_f2)
% Bien do nhay bac (kich ban dien ap luoi): U = U_grid [1 + dU1 (t > t_U1) + dU2 (t > t_U2)]
th_g = '2*pi*(f_grid*u+df1*(u>t_f1)*(u-t_f1)+df2*(u>t_f2)*(u-t_f2))';
blk(hb, 'e_grid', 'simulink/User-Defined Functions/Fcn', [80 0 300 40], 'Expr', ...
    sprintf('sqrt(2)*U_grid*(1+dU1*(u>t_U1)+dU2*(u>t_U2))*(sin(%s)+h3*sin(3*%s)+h5*sin(5*%s)+h7*sin(7*%s))', th_g, th_g, th_g, th_g));
blk(hb, 'Grid e_n', 'spsControlledVoltageSourceLib/Controlled Voltage Source', [330 100 370 160], ...
    'Initialize', 'off', 'Orientation', 'down');
blk(hb, 'Ground', 'spsGroundLib/Ground', [335 250 365 275]);
blk(hb, 'i_s meas', 'spsCurrentMeasurementLib/Current Measurement', [420 20 460 50]);
% Mach loc LCL: luoi -> do i_s (dong phia luoi) -> Lg -> nut x -> Li -> cau H; nhanh Cf noi tiep Rd tu nut x ve cuc (-) luoi
blk(hb, 'Lg, rLg', 'spsSeriesRLCBranchLib/Series RLC Branch', [480 20 530 50], ...
    'BranchType', 'RL', 'Resistance', 'rLg', 'Inductance', 'Lg');
blk(hb, 'Li, rLi', 'spsSeriesRLCBranchLib/Series RLC Branch', [560 20 610 50], ...
    'BranchType', 'RL', 'Resistance', 'rLi', 'Inductance', 'Li');
blk(hb, 'Cf, Rd', 'spsSeriesRLCBranchLib/Series RLC Branch', [535 110 565 170], ...
    'BranchType', 'RC', 'Resistance', 'Rd', 'Capacitance', 'Cf', 'Orientation', 'down');
blk(hb, 'H-bridge S1..S4', 'spsUniversalBridgeLib/Universal Bridge', [620 80 720 200], ...
    'Arms', '2', 'Device', 'IGBT / Diodes', 'SnubberResistance', '1e5', 'SnubberCapacitance', 'inf', ...
    'Ron', 'Ron_sw', 'ForwardVoltages', 'Vf_sw');
if ESR > 0, cb = {'BranchType', 'RC', 'Resistance', 'ESR'}; else, cb = {'BranchType', 'C'}; end
blk(hb, 'Cdc', 'spsSeriesRLCBranchLib/Series RLC Branch', [800 110 830 170], ...
    cb{:}, 'Capacitance', 'C', 'Setx0', 'on', 'InitialVoltage', 'Vc0', 'Orientation', 'down');
% Tai mot chieu: nguon dong i_t (nhu Hinh 5.15 bai giang), 50% tai = I_load/2, 100% tai = I_load
blk(hb, 'Load i_t', 'spsControlledCurrentSourceLib/Controlled Current Source', [1060 110 1100 170], ...
    'Initialize', 'off', 'Orientation', 'down');
blk(hb, 'i_t gain', 'simulink/Math Operations/Gain', [1020 -45 1050 -25], 'Gain', 'I_load/2');
blk(hb, 'i_t 50%', 'simulink/Sources/Constant', [1020 10 1050 30], 'Value', 'I_load/2');
blk(hb, 'i_t sum', 'simulink/Math Operations/Sum', [1080 -30 1100 -10], 'Inputs', '+++');
% kich ban nghich luu: tai t_rev, i_t (dang 50 %) -> I_rev < 0
blk(hb, 'Load rev', 'simulink/Sources/Step', [900 40 930 70], 'Time', 't_rev', 'Before', '0', 'After', '1');
blk(hb, 'i_t rev gain', 'simulink/Math Operations/Gain', [980 40 1010 70], 'Gain', 'I_rev - I_load/2');
blk(hb, 'v_dc meas', 'spsVoltageMeasurementLib/Voltage Measurement', [1320 110 1360 170]);
blk(hb, 'e_n meas', 'spsVoltageMeasurementLib/Voltage Measurement', [180 110 220 170]);
blk(hb, 'Load up', 'simulink/Sources/Step', [900 -80 930 -50], 'Time', 't_up', 'Before', '0', 'After', '1');
blk(hb, 'Load down', 'simulink/Sources/Step', [900 -20 930 10], 'Time', 't_down', 'Before', '0', 'After', '1');
blk(hb, 'Load cmd', 'simulink/Math Operations/Sum', [980 -45 1000 -25], 'Inputs', '+-');
blk(hb, 'From G', 'simulink/Signal Routing/From', [540 230 600 250], 'GotoTag', 'G');
blk(hb, 'Goto i_s', 'simulink/Signal Routing/Goto', [500 -40 560 -20], 'GotoTag', 'i_s', 'TagVisibility', 'global');
blk(hb, 'Goto e_n', 'simulink/Signal Routing/Goto', [260 200 320 220], 'GotoTag', 'e_n', 'TagVisibility', 'global');
blk(hb, 'Goto v_dc', 'simulink/Signal Routing/Goto', [1400 130 1460 150], 'GotoTag', 'v_dc', 'TagVisibility', 'global');

sl(hb, 'Clock', 1, 'e_grid', 1);
sl(hb, 'e_grid', 1, 'Grid e_n', 1);
sl(hb, 'From G', 1, 'H-bridge S1..S4', 1);
sl(hb, 'i_s meas', 1, 'Goto i_s', 1);
sl(hb, 'e_n meas', 1, 'Goto e_n', 1);
sl(hb, 'v_dc meas', 1, 'Goto v_dc', 1);
sl(hb, 'Load up', 1, 'Load cmd', 1);
sl(hb, 'Load down', 1, 'Load cmd', 2);
sl(hb, 'Load cmd', 1, 'i_t gain', 1);
sl(hb, 'i_t gain', 1, 'i_t sum', 1);
sl(hb, 'i_t 50%', 1, 'i_t sum', 2);
sl(hb, 'Load rev', 1, 'i_t rev gain', 1);
sl(hb, 'i_t rev gain', 1, 'i_t sum', 3);
sl(hb, 'i_t sum', 1, 'Load i_t', 1);
% nhanh AC: e_n(+) -> do dong -> Lg -> nut x -> Li -> diem a ; diem b -> e_n(-); Cf, Rd: nut x -> e_n(-)
% (RConn cua Controlled Voltage Source la cuc "+")
pl(hb, 'Grid e_n', 'R', 1, 'i_s meas', 'L', 1);
pl(hb, 'i_s meas', 'R', 1, 'Lg, rLg', 'L', 1);
pl(hb, 'Lg, rLg', 'R', 1, 'Li, rLi', 'L', 1);
pl(hb, 'Li, rLi', 'R', 1, 'H-bridge S1..S4', 'L', 1);
pl(hb, 'Cf, Rd', 'L', 1, 'Lg, rLg', 'R', 1);
pl(hb, 'Cf, Rd', 'R', 1, 'Grid e_n', 'L', 1);
pl(hb, 'H-bridge S1..S4', 'L', 2, 'Grid e_n', 'L', 1);
pl(hb, 'Ground', 'L', 1, 'Grid e_n', 'L', 1);
pl(hb, 'e_n meas', 'L', 1, 'Grid e_n', 'R', 1);
pl(hb, 'e_n meas', 'L', 2, 'Grid e_n', 'L', 1);
% phia DC
pl(hb, 'H-bridge S1..S4', 'R', 1, 'Cdc', 'L', 1);
pl(hb, 'H-bridge S1..S4', 'R', 2, 'Cdc', 'R', 1);
pl(hb, 'Cdc', 'L', 1, 'Load i_t', 'L', 1);
pl(hb, 'Cdc', 'R', 1, 'Load i_t', 'R', 1);
pl(hb, 'v_dc meas', 'L', 1, 'Cdc', 'L', 1);
pl(hb, 'v_dc meas', 'L', 2, 'Cdc', 'R', 1);

%% ===================== AC_DC CONTROLLER ==============================
if isd
    ctrl_dsp(ctl);
else
    ctrl_cont(ctl, t_dead);
end

%% ===================== RESULT ========================================
tags = {'e_n', 'i_s', 'i_ref', 'v_dc', 'v_ref', 'Im', 'm', 'theta', 'f_pll', 'v_dcf', 'us_ref'};
for k = 1:numel(tags)
    blk(res, ['From ' tags{k}], 'simulink/Signal Routing/From', [20 20+45*k 80 40+45*k], 'GotoTag', tags{k});
end
blk(res, 'Clock', 'simulink/Sources/Clock', [20 10 50 40]);
blk(res, 'Mux', 'simulink/Signal Routing/Mux', [150 10 155 560], 'Inputs', num2str(numel(tags) + 1));
blk(res, 'simlog', 'simulink/Sinks/To Workspace', [200 265 260 295], ...
    'VariableName', 'simlog', 'SaveFormat', 'Array', 'SampleTime', 'Ts_log', 'MaxDataPoints', 'inf');
sl(res, 'Clock', 1, 'Mux', 1);
for k = 1:numel(tags), sl(res, ['From ' tags{k}], 1, 'Mux', k + 1); end
sl(res, 'Mux', 1, 'simlog', 1);
% Scope de xem nhanh
blk(res, 'Gain i_s x10', 'simulink/Math Operations/Gain', [330 60 360 90], 'Gain', '10');
blk(res, 'Scope e_n, 10 i_s', 'simulink/Sinks/Scope', [420 55 450 95], 'NumInputPorts', '2');
blk(res, 'Scope v_dc', 'simulink/Sinks/Scope', [420 130 450 170], 'NumInputPorts', '2');
blk(res, 'Scope i_s, i_s*', 'simulink/Sinks/Scope', [420 205 450 245], 'NumInputPorts', '2');
blk(res, 'Scope Im, m, f', 'simulink/Sinks/Scope', [420 280 450 330], 'NumInputPorts', '3');
fr = @(t, y) blk(res, ['F2 ' t num2str(y)], 'simulink/Signal Routing/From', [260 y 320 y+20], 'GotoTag', t);
fr('i_s', 65);   sl(res, 'F2 i_s65', 1, 'Gain i_s x10', 1); sl(res, 'Gain i_s x10', 1, 'Scope e_n, 10 i_s', 2);
fr('e_n', 40);   sl(res, 'F2 e_n40', 1, 'Scope e_n, 10 i_s', 1);
fr('v_dc', 135); sl(res, 'F2 v_dc135', 1, 'Scope v_dc', 1);
fr('v_ref', 160);sl(res, 'F2 v_ref160', 1, 'Scope v_dc', 2);
fr('i_s', 210);  sl(res, 'F2 i_s210', 1, 'Scope i_s, i_s*', 1);
fr('i_ref', 235);sl(res, 'F2 i_ref235', 1, 'Scope i_s, i_s*', 2);
fr('Im', 280);   sl(res, 'F2 Im280', 1, 'Scope Im, m, f', 1);
fr('m', 300);    sl(res, 'F2 m300', 1, 'Scope Im, m, f', 2);
fr('f_pll', 320);sl(res, 'F2 f_pll320', 1, 'Scope Im, m, f', 3);

save_system(mdl, fullfile(here, [mdl '.slx']));
close_system(mdl, 0);
fprintf('Da tao %s.slx\n', mdl);
end

%% ---------------------------------------------------------------------
function blk(sys, name, lib, pos, varargin)
add_block(lib, [sys '/' name], 'Position', pos, varargin{:});
end

function pi_blk(sys, name, pos, P, I, up, lo)
% PI lien tuc co gioi han dau ra + chong bao hoa tich phan kieu clamping
blk(sys, name, 'simulink/Continuous/PID Controller', pos, 'Controller', 'PI', 'P', P, 'I', I, ...
    'LimitOutput', 'on', 'UpperSaturationLimit', up, 'LowerSaturationLimit', lo, 'AntiWindupMode', 'clamping');
end

function trig_sub(sub, pos, ins, outs, script)
% Subsystem kich theo suon len cua xung nhip, ben trong la MATLAB Function goi chuong trinh DSP
if ischar(outs), outs = {outs}; end
add_block('built-in/Subsystem', sub, 'Position', pos);
add_block('built-in/TriggerPort', [sub '/Trigger'], 'TriggerType', 'rising', 'Position', [150 10 170 30]);
fb = [sub '/f'];
add_block('simulink/User-Defined Functions/MATLAB Function', fb, 'Position', [150 60 290 60+40*max(numel(ins), numel(outs))]);
ch = sfroot().find('-isa', 'Stateflow.EMChart', 'Path', fb);
ch.Script = script;
d = ch.find('-isa', 'Stateflow.Data', 'Name', 'P_dsp');  d.Scope = 'Parameter';
for j = 1:numel(ins)
    add_block('built-in/Inport', [sub '/' ins{j}], 'Position', [30 60+40*j 60 75+40*j]);
    add_line(sub, [ins{j} '/1'], sprintf('f/%d', j), 'autorouting', 'on');
end
for j = 1:numel(outs)
    add_block('built-in/Outport', [sub '/' outs{j}], 'Position', [360 60+40*j 390 75+40*j]);
    add_line(sub, sprintf('f/%d', j), [outs{j} '/1'], 'autorouting', 'on');
end
end

function sl(sys, a, pa, b, pb)
add_line(sys, sprintf('%s/%d', a, pa), sprintf('%s/%d', b, pb), 'autorouting', 'on');
end

function pl(sys, a, sa, ia, b, sb, ib)
% noi cong vat ly: sa/sb = 'L' (LConn) hoac 'R' (RConn)
ha = get_param([sys '/' a], 'PortHandles');  hb = get_param([sys '/' b], 'PortHandles');
pa = ha.([sa 'Conn']);  pb = hb.([sb 'Conn']);
add_line(sys, pa(ia), pb(ib), 'autorouting', 'on');
end

function ctrl_cont(c, t_dead)
%% BO DIEU KHIEN LIEN TUC (Phan 4): PI ap, PR, SOGI-PLL dang ham truyen s; PWM don cuc so sanh truc tiep
blk(c, 'From i_s', 'simulink/Signal Routing/From', [20 300 80 320], 'GotoTag', 'i_s');
blk(c, 'From v_dc', 'simulink/Signal Routing/From', [20 200 80 220], 'GotoTag', 'v_dc');
blk(c, 'From e_n', 'simulink/Signal Routing/From', [20 420 80 440], 'GotoTag', 'e_n');
blk(c, 'ADC i_s', 'simulink/Math Operations/Gain', [110 295 140 325], 'Gain', '1');
blk(c, 'ADC v_dc', 'simulink/Math Operations/Gain', [110 195 140 225], 'Gain', '1');
blk(c, 'ADC e_n', 'simulink/Math Operations/Gain', [110 415 140 445], 'Gain', '1');
blk(c, 'Enable (t_en)', 'simulink/Sources/Step', [20 30 50 60], 'Time', 't_en', 'Before', '0', 'After', '1', 'SampleTime', '0');
blk(c, 'Clock', 'simulink/Sources/Clock', [20 110 50 140]);
blk(c, 'u_dc* ramp', 'simulink/User-Defined Functions/Fcn', [80 105 240 145], 'Expr', ...
    'Vref0 + (Vdc - Vref0)*(u - t_en)/t_ramp');
blk(c, 'Sat ramp', 'simulink/Discontinuities/Saturation', [260 110 290 140], 'UpperLimit', 'Vdc', 'LowerLimit', 'Vref0');
blk(c, 'Ref', 'simulink/Math Operations/Gain', [320 110 350 140], 'Gain', '1');

% ---- Loc Notch 100 Hz tren u_dc do ve (cau truc cai tien) ----
% u_dc,f = u_dc + sw_notch*(G_N u_dc - u_dc)  -> sw_notch = 0: khong loc
nt = [c '/Notch 100 Hz'];
add_block('built-in/Subsystem', nt, 'Position', [200 190 300 230]);
blk(nt, 'u_dc', 'built-in/Inport', [20 50 50 70]);
blk(nt, 'G_N(s)', 'simulink/Continuous/Transfer Fcn', [100 20 220 60], ...
    'Numerator', 'num_Nc', 'Denominator', 'den_Nc');
blk(nt, 'diff', 'simulink/Math Operations/Sum', [250 30 270 50], 'Inputs', '+-');
blk(nt, 'sw_notch', 'simulink/Math Operations/Gain', [300 25 340 55], 'Gain', 'sw_notch');
blk(nt, 'Sum', 'simulink/Math Operations/Sum', [380 50 400 70], 'Inputs', '++');
blk(nt, 'u_dc,f', 'built-in/Outport', [440 50 470 70]);
fn = 'G_N(s)';
sl(nt, 'u_dc', 1, fn, 1); sl(nt, fn, 1, 'diff', 1); sl(nt, 'u_dc', 1, 'diff', 2);
sl(nt, 'diff', 1, 'sw_notch', 1); sl(nt, 'sw_notch', 1, 'Sum', 1); sl(nt, 'u_dc', 1, 'Sum', 2);
sl(nt, 'Sum', 1, 'u_dc,f', 1);

% ---- PLL (SOGI-PLL) ----
pll = [c '/SOGI-PLL'];
add_block('built-in/Subsystem', pll, 'Position', [200 400 320 470]);
blk(pll, 'e_n', 'built-in/Inport', [20 100 50 120]);
blk(pll, 'SOGI D', 'simulink/Continuous/Transfer Fcn', [100 50 220 90], ...
    'Numerator', 'num_Dc', 'Denominator', 'den_Dc');
blk(pll, 'SOGI Q', 'simulink/Continuous/Transfer Fcn', [100 130 220 170], ...
    'Numerator', 'num_Qc', 'Denominator', 'den_Qc');
% Park: e_q = v'cos(th) + qv'sin(th) = Vm sin(theta - th);  e_d = v'sin(th) - qv'cos(th) = Vm cos(...)
blk(pll, 'Park e_q', 'simulink/User-Defined Functions/Fcn', [300 60 460 90], 'Expr', 'u(1)*cos(u(3)) + u(2)*sin(u(3))');
blk(pll, 'Park e_d', 'simulink/User-Defined Functions/Fcn', [300 130 460 160], 'Expr', 'u(1)*sin(u(3)) - u(2)*cos(u(3))');
blk(pll, 'e_d >= 50', 'simulink/Discontinuities/Saturation', [480 130 510 160], 'UpperLimit', 'inf', 'LowerLimit', '50');
blk(pll, 'Park', 'simulink/Math Operations/Product', [530 70 550 120], 'Inputs', '*/');
blk(pll, 'Mux', 'simulink/Signal Routing/Mux', [260 60 265 160], 'Inputs', '3');
sl(pll, 'Mux', 1, 'Park e_q', 1); sl(pll, 'Mux', 1, 'Park e_d', 1);
sl(pll, 'Park e_q', 1, 'Park', 1); sl(pll, 'Park e_d', 1, 'e_d >= 50', 1); sl(pll, 'e_d >= 50', 1, 'Park', 2);
pi_blk(pll, 'PI PLL', [560 75 640 115], 'Kp_pll', 'Ki_pll', 'dw_max', '-dw_max');
blk(pll, 'w0', 'simulink/Sources/Constant', [560 140 600 160], 'Value', 'w0');
blk(pll, 'Sum w', 'simulink/Math Operations/Sum', [680 85 700 105], 'Inputs', '++');
nco = [pll '/NCO'];
add_block('built-in/Subsystem', nco, 'Position', [740 80 790 110]);
blk(nco, 'w', 'built-in/Inport', [20 40 50 60]);
blk(nco, 'theta', 'built-in/Outport', [400 40 430 60]);
% NCO lien tuc: theta = tich phan w, quan trong [0, 2pi)
blk(nco, 'Integrator', 'simulink/Continuous/Integrator', [100 35 140 65], 'WrapState', 'on', ...
    'WrappedStateUpperValue', '2*pi', 'WrappedStateLowerValue', '0');
sl(nco, 'w', 1, 'Integrator', 1); sl(nco, 'Integrator', 1, 'theta', 1);
blk(pll, 'sin', 'simulink/Math Operations/Trigonometric Function', [840 80 880 110], 'Operator', 'sin');
blk(pll, 'to Hz', 'simulink/Math Operations/Gain', [740 160 790 190], 'Gain', '1/(2*pi)');
blk(pll, 'sin(theta)', 'built-in/Outport', [920 85 950 105]);
blk(pll, 'theta', 'built-in/Outport', [920 140 950 160]);
blk(pll, 'f', 'built-in/Outport', [920 165 950 185]);
sl(pll, 'e_n', 1, 'SOGI D', 1);  sl(pll, 'e_n', 1, 'SOGI Q', 1);
sl(pll, 'SOGI D', 1, 'Mux', 1);  sl(pll, 'SOGI Q', 1, 'Mux', 2);  sl(pll, 'NCO', 1, 'Mux', 3);
sl(pll, 'Park', 1, 'PI PLL', 1);
sl(pll, 'PI PLL', 1, 'Sum w', 1); sl(pll, 'w0', 1, 'Sum w', 2);
sl(pll, 'Sum w', 1, 'NCO', 1);   sl(pll, 'NCO', 1, 'sin', 1);
sl(pll, 'sin', 1, 'sin(theta)', 1); sl(pll, 'NCO', 1, 'theta', 1);
sl(pll, 'Sum w', 1, 'to Hz', 1); sl(pll, 'to Hz', 1, 'f', 1);

% ---- Vctrl: dieu chinh dien ap (PI) x sin(theta) ----
vc = [c '/Vctrl'];
add_block('built-in/Subsystem', vc, 'Position', [420 120 540 220]);
blk(vc, 'Uref', 'built-in/Inport', [20 40 50 60]);
blk(vc, 'Udc', 'built-in/Inport', [20 90 50 110]);
blk(vc, 'sin(theta)', 'built-in/Inport', [20 160 50 180]);
blk(vc, 'Enable', 'built-in/EnablePort', [200 0 220 20], 'StatesWhenEnabling', 'reset');
blk(vc, 'Sum', 'simulink/Math Operations/Sum', [100 55 120 75], 'Inputs', '+-');
pi_blk(vc, 'PI voltage', [160 45 260 85], 'Kp_v', 'Ki_v', 'Im_max', '-Im_max');
blk(vc, 'Product', 'simulink/Math Operations/Product', [320 80 350 110]);
blk(vc, 'Is*', 'built-in/Outport', [400 85 430 105], 'OutputWhenDisabled', 'reset', 'InitialOutput', '0');
blk(vc, 'Im*', 'built-in/Outport', [400 30 430 50], 'OutputWhenDisabled', 'reset', 'InitialOutput', '0');
sl(vc, 'Uref', 1, 'Sum', 1); sl(vc, 'Udc', 1, 'Sum', 2);
sl(vc, 'Sum', 1, 'PI voltage', 1); sl(vc, 'PI voltage', 1, 'Product', 1);
sl(vc, 'sin(theta)', 1, 'Product', 2); sl(vc, 'Product', 1, 'Is*', 1);
sl(vc, 'PI voltage', 1, 'Im*', 1);

% ---- Cctrl: dieu chinh dong dien (PR) -> (+ sw_ff*e_n) - u_L* -> chia u_dc -> m ----
cc = [c '/Cctrl'];
add_block('built-in/Subsystem', cc, 'Position', [620 200 740 300]);
blk(cc, 'Is*', 'built-in/Inport', [20 40 50 60]);
blk(cc, 'Is', 'built-in/Inport', [20 90 50 110]);
blk(cc, 'Udc', 'built-in/Inport', [20 160 50 180]);
blk(cc, 'e_n', 'built-in/Inport', [20 220 50 240]);
blk(cc, 'Enable', 'built-in/EnablePort', [200 0 220 20], 'StatesWhenEnabling', 'reset');
blk(cc, 'Sum', 'simulink/Math Operations/Sum', [100 55 120 75], 'Inputs', '+-');
blk(cc, 'PR current', 'simulink/Continuous/Transfer Fcn', [160 45 280 85], ...
    'Numerator', 'num_PRc', 'Denominator', 'den_PRc');
blk(cc, 'sw_ff', 'simulink/Math Operations/Gain', [160 215 200 245], 'Gain', 'sw_ff');
blk(cc, 'u_s* = FF - u_L*', 'simulink/Math Operations/Sum', [320 55 340 95], 'Inputs', '-+');
blk(cc, 'Udc >= 50', 'simulink/Discontinuities/Saturation', [100 155 140 185], 'UpperLimit', 'inf', 'LowerLimit', '50');
blk(cc, 'Divide', 'simulink/Math Operations/Product', [400 60 430 120], 'Inputs', '*/');
blk(cc, 'Sat m', 'simulink/Discontinuities/Saturation', [470 75 510 105], 'UpperLimit', '1', 'LowerLimit', '-1');
blk(cc, 'm', 'built-in/Outport', [560 80 590 100], 'OutputWhenDisabled', 'reset', 'InitialOutput', '0');
blk(cc, 'us*', 'built-in/Outport', [560 20 590 40], 'OutputWhenDisabled', 'reset', 'InitialOutput', '0');
sl(cc, 'Is*', 1, 'Sum', 1); sl(cc, 'Is', 1, 'Sum', 2);
% khu hai bac 3, 5, 7 song song voi PR (sw_hc = 0: chi PR)
blk(cc, 'Sum PR+HC', 'simulink/Math Operations/Sum', [290 50 305 90], 'Inputs', '++');
blk(cc, 'Sum HC', 'simulink/Math Operations/Sum', [230 120 245 180], 'Inputs', '+++');
blk(cc, 'sw_hc', 'simulink/Math Operations/Gain', [255 135 280 165], 'Gain', 'sw_hc');
for j = 1:3
    blk(cc, sprintf('HC %d', j), 'simulink/Continuous/Transfer Fcn', [160 95+40*j 220 125+40*j], ...
        'Numerator', sprintf('[2*K_hc(%d)*wrc 0]', j), 'Denominator', sprintf('[1 2*wrc (H_hc(%d)*w0)^2]', j));
    sl(cc, 'Sum', 1, sprintf('HC %d', j), 1); sl(cc, sprintf('HC %d', j), 1, 'Sum HC', j);
end
sl(cc, 'Sum HC', 1, 'sw_hc', 1); sl(cc, 'sw_hc', 1, 'Sum PR+HC', 2);
sl(cc, 'Sum', 1, 'PR current', 1); sl(cc, 'PR current', 1, 'Sum PR+HC', 1);
sl(cc, 'Sum PR+HC', 1, 'u_s* = FF - u_L*', 1);
sl(cc, 'e_n', 1, 'sw_ff', 1); sl(cc, 'sw_ff', 1, 'u_s* = FF - u_L*', 2);
sl(cc, 'u_s* = FF - u_L*', 1, 'Divide', 1); sl(cc, 'Udc', 1, 'Udc >= 50', 1); sl(cc, 'Udc >= 50', 1, 'Divide', 2);
sl(cc, 'Divide', 1, 'Sat m', 1); sl(cc, 'Sat m', 1, 'm', 1); sl(cc, 'u_s* = FF - u_L*', 1, 'us*', 1);

% ---- PWM don cuc (unipolar) + thoi gian chet ----
pw = [c '/Unipolar PWM'];
add_block('built-in/Subsystem', pw, 'Position', [880 200 1000 300]);
blk(pw, 'm', 'built-in/Inport', [20 60 50 80]);
blk(pw, 'Enable', 'built-in/Inport', [20 220 50 240]);
blk(pw, 'Carrier 20 kHz', 'simulink/Sources/Repeating Sequence', [20 130 70 160], ...
    'rep_seq_t', '[0 Ts/2 Ts]', 'rep_seq_y', '[-1 1 -1]');
blk(pw, 'Gain -1', 'simulink/Math Operations/Gain', [90 100 120 120], 'Gain', '-1');
blk(pw, 'Leg a', 'simulink/Logic and Bit Operations/Relational Operator', [160 60 190 100], 'Operator', '>');
blk(pw, 'Leg b', 'simulink/Logic and Bit Operations/Relational Operator', [160 120 190 160], 'Operator', '>');
blk(pw, 'NOT a', 'simulink/Logic and Bit Operations/Logical Operator', [230 90 260 110], 'Operator', 'NOT');
blk(pw, 'NOT b', 'simulink/Logic and Bit Operations/Logical Operator', [230 160 260 180], 'Operator', 'NOT');
blk(pw, 'Mux', 'simulink/Signal Routing/Mux', [300 50 305 190], 'Inputs', '4');
blk(pw, 'to double', 'simulink/Signal Attributes/Data Type Conversion', [470 105 510 135], 'OutDataTypeStr', 'double');
blk(pw, 'Gate enable', 'simulink/Math Operations/Product', [540 110 570 160]);
blk(pw, 'G', 'built-in/Outport', [610 125 640 145]);
sl(pw, 'm', 1, 'Leg a', 1); sl(pw, 'Carrier 20 kHz', 1, 'Leg a', 2);
sl(pw, 'm', 1, 'Gain -1', 1); sl(pw, 'Gain -1', 1, 'Leg b', 1); sl(pw, 'Carrier 20 kHz', 1, 'Leg b', 2);
sl(pw, 'Leg a', 1, 'NOT a', 1); sl(pw, 'Leg b', 1, 'NOT b', 1);
sl(pw, 'Leg a', 1, 'Mux', 1); sl(pw, 'NOT a', 1, 'Mux', 2); sl(pw, 'Leg b', 1, 'Mux', 3); sl(pw, 'NOT b', 1, 'Mux', 4);
if t_dead > 0
    % thoi gian chet: tre suon len t_dead (g_out = g AND g(t - t_dead)), suon xuong giu nguyen
    blk(pw, 'Delay t_dead', 'simulink/Discrete/Delay', [330 140 380 170], ...
        'DelayLength', 'round(t_dead/Ts_sim)', 'SampleTime', 'Ts_sim', 'InitialCondition', '0');
    blk(pw, 'AND', 'simulink/Logic and Bit Operations/Logical Operator', [410 95 440 135], 'Operator', 'AND');
    sl(pw, 'Mux', 1, 'AND', 1); sl(pw, 'Mux', 1, 'Delay t_dead', 1); sl(pw, 'Delay t_dead', 1, 'AND', 2);
    sl(pw, 'AND', 1, 'to double', 1);
else
    sl(pw, 'Mux', 1, 'to double', 1);
end
sl(pw, 'to double', 1, 'Gate enable', 1); sl(pw, 'Enable', 1, 'Gate enable', 2);
sl(pw, 'Gate enable', 1, 'G', 1);

blk(c, 'Calc delay z^-1', 'simulink/Math Operations/Gain', [790 230 830 270], 'Gain', '1');
blk(c, 'Goto G', 'simulink/Signal Routing/Goto', [1040 240 1100 260], 'GotoTag', 'G', 'TagVisibility', 'global');
gotos = {'v_ref', 'Im', 'i_ref', 'm', 'theta', 'f_pll', 'us_ref', 'EN', 'v_dcf'};
for k = 1:numel(gotos)
    blk(c, ['Goto ' gotos{k}], 'simulink/Signal Routing/Goto', [1040 320+40*k 1100 340+40*k], ...
        'GotoTag', gotos{k}, 'TagVisibility', 'global');
end
sl(c, 'From i_s', 1, 'ADC i_s', 1); sl(c, 'From v_dc', 1, 'ADC v_dc', 1); sl(c, 'From e_n', 1, 'ADC e_n', 1);
sl(c, 'Clock', 1, 'u_dc* ramp', 1); sl(c, 'u_dc* ramp', 1, 'Sat ramp', 1); sl(c, 'Sat ramp', 1, 'Ref', 1);
sl(c, 'ADC e_n', 1, 'SOGI-PLL', 1);
sl(c, 'ADC v_dc', 1, 'Notch 100 Hz', 1);
sl(c, 'Ref', 1, 'Vctrl', 1); sl(c, 'Notch 100 Hz', 1, 'Vctrl', 2); sl(c, 'SOGI-PLL', 1, 'Vctrl', 3);
sl(c, 'Vctrl', 1, 'Cctrl', 1); sl(c, 'ADC i_s', 1, 'Cctrl', 2); sl(c, 'ADC v_dc', 1, 'Cctrl', 3);
sl(c, 'ADC e_n', 1, 'Cctrl', 4);
sl(c, 'Cctrl', 1, 'Calc delay z^-1', 1); sl(c, 'Calc delay z^-1', 1, 'Unipolar PWM', 1);
sl(c, 'Enable (t_en)', 1, 'Unipolar PWM', 2);
sl(c, 'Unipolar PWM', 1, 'Goto G', 1);
add_line(c, 'Enable (t_en)/1', 'Vctrl/Enable', 'autorouting', 'on');
add_line(c, 'Enable (t_en)/1', 'Cctrl/Enable', 'autorouting', 'on');
sl(c, 'Ref', 1, 'Goto v_ref', 1); sl(c, 'Vctrl', 2, 'Goto Im', 1); sl(c, 'Vctrl', 1, 'Goto i_ref', 1);
sl(c, 'Calc delay z^-1', 1, 'Goto m', 1); sl(c, 'SOGI-PLL', 2, 'Goto theta', 1); sl(c, 'SOGI-PLL', 3, 'Goto f_pll', 1);
sl(c, 'Cctrl', 2, 'Goto us_ref', 1); sl(c, 'Enable (t_en)', 1, 'Goto EN', 1);
sl(c, 'Notch 100 Hz', 1, 'Goto v_dcf', 1);
end

function ctrl_dsp(c)
%% BO DIEU KHIEN SO TREN DSP (Phan 5): ADC 12 bit -> ngat T_s (dsp_isr.m) -> thanh ghi so sanh -> PWM 16 bit
% ADC: lay mau tai day song mang (t = k*T_s), ma = offset + x/X_max*full_scale, luong tu + gioi han 0..4095
sig = {'i_s', 'I_b', '2048';  'e_n', 'U_b', '2048';  'v_dc', 'Udc_b', '0'};
for r = 1:3
    y = 60 + 90*(r - 1);  n = sig{r, 1};
    blk(c, ['From ' n], 'simulink/Signal Routing/From', [20 y 80 y+20], 'GotoTag', n);
    blk(c, ['Sample ' n], 'simulink/Discrete/Zero-Order Hold', [110 y-5 140 y+25], 'SampleTime', 'Ts');
    if strcmp(sig{r, 3}, '0'), g = ['4096/' sig{r, 2}]; else, g = ['2048/' sig{r, 2}]; end
    blk(c, ['ADC gain ' n], 'simulink/Math Operations/Gain', [170 y-5 220 y+25], 'Gain', g);
    blk(c, ['ADC offset ' n], 'simulink/Math Operations/Bias', [250 y-5 290 y+25], 'Bias', sig{r, 3});
    blk(c, ['ADC 12 bit ' n], 'simulink/Discontinuities/Quantizer', [320 y-5 360 y+25], 'QuantizationInterval', 'q_adc');
    blk(c, ['ADC range ' n], 'simulink/Discontinuities/Saturation', [390 y-5 430 y+25], 'UpperLimit', '4095', 'LowerLimit', '0');
    sl(c, ['From ' n], 1, ['Sample ' n], 1); sl(c, ['Sample ' n], 1, ['ADC gain ' n], 1);
    sl(c, ['ADC gain ' n], 1, ['ADC offset ' n], 1); sl(c, ['ADC offset ' n], 1, ['ADC 12 bit ' n], 1);
    sl(c, ['ADC 12 bit ' n], 1, ['ADC range ' n], 1);
end
blk(c, 'Mux ADC', 'simulink/Signal Routing/Mux', [470 50 475 260], 'Inputs', '3');
for r = 1:3, sl(c, ['ADC range ' sig{r, 1}], 1, 'Mux ADC', r); end
% Hai xung nhip (theo y kien GV): moi bo dieu chinh la mot subsystem duoc kich theo xung cua no
%  - SOC/ADCINT tai CTR = 0, chu ky T_s = 50 us  -> "Vong dong + PLL (T_s)"  (dsp_isr.m)
%  - CPU timer, chu ky T_v = 1 ms (= 20 T_s)     -> "Vong ap PI (T_v)"       (dsp_vloop.m)
blk(c, 'SOC: CTR = 0 (T_s = 50 us)', 'simulink/Sources/Pulse Generator', [470 300 510 330], ...
    'PulseType', 'Time based', 'Period', 'Ts', 'PulseWidth', '50', 'PhaseDelay', '0', 'Amplitude', '1');
blk(c, 'CPU timer (T_v = 1 ms)', 'simulink/Sources/Pulse Generator', [470 380 510 410], ...
    'PulseType', 'Time based', 'Period', 'Tv', 'PulseWidth', '50', 'PhaseDelay', '0', 'Amplitude', '1');
blk(c, 'Time', 'simulink/Sources/Digital Clock', [470 440 510 470], 'SampleTime', 'Ts');
vs = [c '/Vong ap PI (T_v = 1 ms)'];
trig_sub(vs, [560 360 680 440], {'adc', 't'}, 'vl', ...
    sprintf(['function vl = vloop(adc, t, P_dsp)\n' ...
             '%% Vong ap: goi moi T_v = 1 ms (CPU timer)\n' ...
             'vl = dsp_vloop(adc, t, P_dsp);\n']));
is = [c '/Vong dong + PLL (T_s = 50 us)'];
trig_sub(is, [560 120 680 200], {'adc', 'vl'}, {'cmp', 'dbg'}, ...
    sprintf(['function [cmp, dbg] = isr(adc, vl, P_dsp)\n' ...
             '%% Ngat ADC moi T_s = 50 us: vong dong (PR + khu hai), SOGI-PLL\n' ...
             '[cmp, dbg] = dsp_isr(adc, vl, P_dsp);\n']));
sl(c, 'Mux ADC', 1, 'Vong ap PI (T_v = 1 ms)', 1); sl(c, 'Time', 1, 'Vong ap PI (T_v = 1 ms)', 2);
add_line(c, 'CPU timer (T_v = 1 ms)/1', 'Vong ap PI (T_v = 1 ms)/Trigger', 'autorouting', 'on');
sl(c, 'Mux ADC', 1, 'Vong dong + PLL (T_s = 50 us)', 1); sl(c, 'Vong ap PI (T_v = 1 ms)', 1, 'Vong dong + PLL (T_s = 50 us)', 2);
add_line(c, 'SOC: CTR = 0 (T_s = 50 us)/1', 'Vong dong + PLL (T_s = 50 us)/Trigger', 'autorouting', 'on');
% Thanh ghi so sanh nap o day song mang ke tiep (shadow register) -> tre tinh toan z^-1
blk(c, 'Shadow reg z^-1', 'simulink/Discrete/Unit Delay', [700 120 740 160], 'SampleTime', 'Ts');
sl(c, 'Vong dong + PLL (T_s = 50 us)', 1, 'Shadow reg z^-1', 1);
% PWM 16 bit: bo dem len-xuong 0..TBPRD; nhanh a dan khi CTR < CMPA, nhanh b dan khi CTR < CMPB
pw = [c '/ePWM 16 bit'];
add_block('built-in/Subsystem', pw, 'Position', [790 110 900 170]);
blk(pw, 'CMP', 'built-in/Inport', [20 60 50 80]);
blk(pw, 'Demux', 'simulink/Signal Routing/Demux', [80 40 85 120], 'Outputs', '3');
blk(pw, 'CTR (TBPRD)', 'simulink/Sources/Repeating Sequence', [20 160 70 190], ...
    'rep_seq_t', '[0 Ts/2 Ts]', 'rep_seq_y', '[0 TBPRD 0]');
blk(pw, 'Leg a', 'simulink/Logic and Bit Operations/Relational Operator', [160 50 190 90], 'Operator', '<');
blk(pw, 'Leg b', 'simulink/Logic and Bit Operations/Relational Operator', [160 120 190 160], 'Operator', '<');
blk(pw, 'NOT a', 'simulink/Logic and Bit Operations/Logical Operator', [230 80 260 100], 'Operator', 'NOT');
blk(pw, 'NOT b', 'simulink/Logic and Bit Operations/Logical Operator', [230 150 260 170], 'Operator', 'NOT');
blk(pw, 'Mux', 'simulink/Signal Routing/Mux', [300 40 305 180], 'Inputs', '4');
blk(pw, 'to double', 'simulink/Signal Attributes/Data Type Conversion', [330 95 370 125], 'OutDataTypeStr', 'double');
blk(pw, 'Gate enable', 'simulink/Math Operations/Product', [410 100 440 150]);
blk(pw, 'G', 'built-in/Outport', [480 115 510 135]);
blk(pw, 'EN', 'built-in/Outport', [480 175 510 195]);
sl(pw, 'CMP', 1, 'Demux', 1);
sl(pw, 'CTR (TBPRD)', 1, 'Leg a', 1); sl(pw, 'Demux', 1, 'Leg a', 2);
sl(pw, 'CTR (TBPRD)', 1, 'Leg b', 1); sl(pw, 'Demux', 2, 'Leg b', 2);
sl(pw, 'Leg a', 1, 'NOT a', 1); sl(pw, 'Leg b', 1, 'NOT b', 1);
sl(pw, 'Leg a', 1, 'Mux', 1); sl(pw, 'NOT a', 1, 'Mux', 2); sl(pw, 'Leg b', 1, 'Mux', 3); sl(pw, 'NOT b', 1, 'Mux', 4);
sl(pw, 'Mux', 1, 'to double', 1); sl(pw, 'to double', 1, 'Gate enable', 1); sl(pw, 'Demux', 3, 'Gate enable', 2);
sl(pw, 'Gate enable', 1, 'G', 1); sl(pw, 'Demux', 3, 'EN', 1);
sl(c, 'Shadow reg z^-1', 1, 'ePWM 16 bit', 1);
blk(c, 'Goto G', 'simulink/Signal Routing/Goto', [960 110 1020 130], 'GotoTag', 'G', 'TagVisibility', 'global');
blk(c, 'Goto EN', 'simulink/Signal Routing/Goto', [960 160 1020 180], 'GotoTag', 'EN', 'TagVisibility', 'global');
sl(c, 'ePWM 16 bit', 1, 'Goto G', 1); sl(c, 'ePWM 16 bit', 2, 'Goto EN', 1);
% Tin hieu quan sat (don vi vat ly)
tags = {'i_ref', 'Im', 'theta', 'f_pll', 'm', 'v_ref', 'us_ref', 'v_dcf'};
blk(c, 'Demux dbg', 'simulink/Signal Routing/Demux', [700 240 705 460], 'Outputs', num2str(numel(tags)));
sl(c, 'Vong dong + PLL (T_s = 50 us)', 2, 'Demux dbg', 1);
for k = 1:numel(tags)
    blk(c, ['Goto ' tags{k}], 'simulink/Signal Routing/Goto', [760 230+28*k 820 245+28*k], ...
        'GotoTag', tags{k}, 'TagVisibility', 'global');
    sl(c, 'Demux dbg', k, ['Goto ' tags{k}], 1);
end
end
