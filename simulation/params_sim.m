%% THAM SO MO PHONG - CHINH LUU TICH CUC 1 PHA (EE4331 - Bai 26, Phan 4)
% Cau truc dieu khien dung nhu bai giang (Hinh 5.1):
%   u_dc* - u_dc -> PI ap -> x sin(theta) (PLL) -> i_s* - i_s -> PR -> u_s* -> : u_dc -> m -> PWM don cuc
% Cau truc de xuat (Phan 4, muc cai tien): sw_notch = 1 (loc Notch 100 Hz tren u_dc do ve) va
% sw_ff = 1 (feedforward e_n truoc khoi chia): u_s* = sw_ff*e_n - u_L*.
% Chay file nay truoc khi mo / chay AR_cont.slx, AR_digital.slx (build_model.m va run_*.m tu goi).

%% 1. Mach luc
U_n    = 220;              % V rms
f_n    = 50;               % Hz
w0     = 2*pi*f_n;
Vm     = sqrt(2)*U_n;      % 311.1 V
P      = 2000;             % W
L      = 5e-3;             % H
rL     = 0.1;              % Ohm
C      = 2200e-6;          % F
Vdc    = 400;              % V
R_load = Vdc^2/P;          % 80 Ohm (100% tai)
fs     = 20e3;             % Hz - tan so song mang PWM
Ts     = 1/fs;             % 50 us - chu ky trich mau / tinh toan
Td     = 1.5*Ts;           % tre tuong duong dung khi thiet ke

%% 1b. Phan tu ban dan (Phan 4): giu thiet lap MAC DINH cua Universal Bridge (IGBT / Diodes)
Ron_sw = 1e-3;             % Ohm - dien tro dan (mac dinh)
Vf_sw  = [0 0];            % V   - sut ap thuan IGBT / diode (mac dinh)
t_dead = 0;                % s   - thoi gian chet (0 = khong co; build_model chi them khoi tre khi > 0)
ESR    = 0;                % Ohm - dien tro noi tiep tu Cdc (0 = tu ly tuong)

%% 2. Luoi dien (kich ban) - bien do tuong doi cua song hai bac 3, 5, 7
U_grid = U_n;  f_grid = f_n;
h3 = 0;  h5 = 0;  h7 = 0;  % luoi ly tuong (run_case.m ghi de theo kich ban)

%% 3. Vong dong dien - PR (fc = 1 kHz, PM = 60 deg tinh ca tre Td) - muc 3.4
fc_i = 1000;  wc_i = 2*pi*fc_i;  PM_i = 60;
Gc   = exp(-1j*wc_i*Td)/(1j*wc_i*L + rL);
Ac   = PM_i - (angle(Gc)*180/pi + 180);
Kp_i = cosd(Ac)/abs(Gc);                              % 31.37
Kr_i = tand(-Ac)*Kp_i*(wc_i^2 - w0^2)/wc_i;           % 1.093e4
wrc  = pi;                                            % PR khong ly tuong

%% 4. Vong dien ap - PI gan cuc (bai giang Control of DC_AC tr. 26-27) - muc 3.5
%  Doi tuong: khau tich phan G_v(s) = V_g/(C V_dc s), V_g = E/2 (i_s* = I.sin(theta), I la bien do)
%  Kp = 2 xi wn C V_dc / V_g,  Ki = wn^2 C V_dc / V_g
me     = Vm/Vdc;
Kv_b   = me*R_load/4;                                 % (chi de kiem tra voi tai R)
Tv     = R_load*C/2;
Kv_s   = (Vm/2)/(C*Vdc);                              % 176.8 1/s.(V/A)
xi_v   = 0.707;  fn_v = 4.5;                          % H3 do gon 100 Hz ~ 3,2% < 4%
Kp_v   = 2*xi_v*(2*pi*fn_v)/Kv_s;                     % 0.226 A/V
Ki_v   = (2*pi*fn_v)^2/Kv_s;                          % 4.52 A/(V.s)
Tov    = NaN;                                         % (phuong phap cu theo T_ov - khong dung)
Im_max = 20;                                          % A

%% 4b. Cau truc cai tien: loc Notch 100 Hz + feedforward e_n
sw_notch = 0;  sw_ff = 0;                             % 0 = cau truc bai giang (co so)
wN     = 2*w0;  Q_N = 1;                              % G_N = (s^2 + wN^2)/(s^2 + wN/Q s + wN^2)
Tov_imp = 0.015;                                      % co Notch -> giam T_ov ve 15 ms

%% 5. SOGI-PLL - muc 3.6
k_sogi = sqrt(2);
zeta_p = 0.71;  wn_p = 2*pi*20;
Kp_pll = 2*zeta_p*wn_p;                               % 178.4 (sai lech e_q da chuan hoa theo e_d)
Ki_pll = wn_p^2;                                      % 15791
dw_max = 30;                                          % rad/s

% Ham truyen lien tuc (Phan 4 - bo dieu khien tuong tu)
num_PRc = [Kp_i, 2*wrc*Kp_i + Kr_i, Kp_i*w0^2];  den_PRc = [1, 2*wrc, w0^2];
num_Dc  = [k_sogi*w0, 0];   den_Dc = [1, k_sogi*w0, w0^2];
num_Qc  = k_sogi*w0^2;      den_Qc = [1, k_sogi*w0, w0^2];
num_Nc  = [1, 0, wN^2];     den_Nc = [1, wN/Q_N, wN^2];

%% 6. Bo dieu khien so tren DSP (Phan 5, theo tai lieu "Digital PE")
%  ADC 12 bit -> chuan hoa (-1, 1) -> thuat toan (float32) -> he so dieu che -> so dem PWM 16 bit
TBCLK  = 100e6;                 % Hz - xung nhip bo dem PWM (TMS320F28379D)
TBPRD  = TBCLK/(2*fs);          % 2500 - chu ky dem len-xuong cho f_s = 20 kHz
N_adc  = 12;                    % bit
q_adc  = 1;                     % buoc luong tu ADC (ma): 1 = ADC 12 bit, 1e-6 = coi nhu khong luong tu
% Gia tri lon nhat cua mach do (co so chuan hoa): Is_max, Us_max, Udc_max, F_max
I_b    = 20;                    % A   - dong luoi +-20 A  (luong cuc)
U_b    = 450;                   % V   - dien ap luoi +-450 V (luong cuc)
Udc_b  = 500;                   % V   - dien ap DC 0..500 V (don cuc)
F_b    = 100;                   % Hz  - tan so
% Moi khau deu roi rac hoa bang Tustin s = 2/Ts (z-1)/(z+1) (khong prewarp): PI ap, PR, SOGI, PI PLL, NCO
pr_method = 2; sw_thd = 0; sogi_method = 1;           % (giu ten bien cu cho run_case; khong con lua chon Euler)
opt_w0 = c2dOptions('Method', 'tustin');
[num_PR, den_PR] = tfdata(c2d(tf(num_PRc, den_PRc), Ts, opt_w0), 'v');
[num_N,  den_N ] = tfdata(c2d(tf(num_Nc, den_Nc), Ts, c2dOptions('Method', 'tustin', 'PrewarpFrequency', wN)), 'v');
[num_D,  den_D ] = tfdata(c2d(tf(num_Dc, den_Dc), Ts, opt_w0), 'v');
[num_Q,  den_Q ] = tfdata(c2d(tf(num_Qc, den_Qc), Ts, opt_w0), 'v');

%% 7. Mo phong
Ts_sim  = 0.25e-6;       % buoc tinh powergui (discrete)
Ts_log  = 20e-6;         % buoc luu du lieu
Vc0     = Vm;            % tu da nap truoc qua cau diode (v_dc(0) = Vm)
t_en    = 0.10;          % cho phep PWM + dieu khien (PLL da khoa pha)
Vref0   = Vm;            % v_dc* doc tu Vm ...
t_ramp  = 0.15;          % ... len 400 V trong 0.15 s
t_up    = 0.60;          % dong them 50% tai (50% -> 100%)
t_down  = 1.00;          % cat 50% tai (100% -> 50%)
t_end   = 1.30;

%% 8. He so da chuan hoa cho DSP (goi lai dsp_par sau khi doi T_ov, sw_*, ...)
dsp_par;
