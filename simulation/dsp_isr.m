function [cmp, dbg] = dsp_isr(adc, P)
%DSP_ISR  Chuong trinh ngat ADC cua bo dieu khien so (Phan 5) - goi moi T_s = 50 us.
%   Viet theo phong cach C tren DSP (TMS320F28379D, float32), theo tai lieu "Digital PE":
%     ADC 12 bit -> chuan hoa (-1, 1) -> thuat toan -> he so dieu che -> so dem so sanh PWM
%   Moi bien trang thai deu o dang tuong doi (pu): dong theo I_b, ap luoi theo U_b,
%   ap DC theo Udc_b, tan so theo F_b, goc theo 2*pi (theta_pu thuoc [0, 1)).
%
%   adc : [i_s e_n u_dc] - ma ADC 0..4095 (i_s, e_n luong cuc, offset 2048; u_dc don cuc)
%   P   : he so da chuan hoa (dsp_par.m)
%   cmp : [CMPA CMPB EN] - gia tri so sanh cho nhanh a, b (0..TBPRD) va cho phep xung
%         (duoc nap vao thanh ghi o chu ky sau -> tre tinh toan z^-1)
%   dbg : [i_s* I_m* theta f m u_dc* u_s* u_dc,f] - don vi vat ly, de quan sat
%#codegen
persistent k st
if isempty(st)
    k  = 0;
    z  = single(0);
    st = struct('vi', z, ...                            % tich phan PI ap
                'x1', z, 'x2', z, ...                   % PR hai tich phan: x1 = v, x2 = w1*w
                'pr', zeros(1, 2, 'single'), ...        % PR Tustin (DF-II chuyen vi)
                'nt', zeros(1, 2, 'single'), ...        % Notch (DF-II chuyen vi)
                'sd', z, 'sq', z, ...                   % SOGI: v', qv'
                'sdz', zeros(1, 2, 'single'), 'sqz', zeros(1, 2, 'single'), ...   % SOGI Tustin (DF-II chuyen vi)
                'pi', z, 'th', z, 'f', single(P.f0));   % PLL: tich phan PI, goc (pu), tan so (pu)
end
k = k + 1;
t = k*P.Ts;

% ---- 1. Chuan hoa ADC (tr. 44): luong cuc out = (in - 2048)/2^12*2, don cuc out = in/2^12 ----
i_s = single((adc(1) - 2048)/4096*2);                  % pu I_b
e_n = single((adc(2) - 2048)/4096*2);                  % pu U_b
udc = single(adc(3)/4096);                             % pu Udc_b

% ---- 2. SOGI ----
if P.sogi_method == 1
    % Tustin prewarp tai 50 Hz: dung bien do va pha tai tan so luoi (2 biquad DF-II chuyen vi)
    st.sd = single(P.b_d(1))*e_n + st.sdz(1);
    st.sdz(1) = single(P.b_d(2))*e_n - single(P.a_d(2))*st.sd + st.sdz(2);
    st.sdz(2) = single(P.b_d(3))*e_n - single(P.a_d(3))*st.sd;
    st.sq = single(P.b_q(1))*e_n + st.sqz(1);
    st.sqz(1) = single(P.b_q(2))*e_n - single(P.a_q(2))*st.sq + st.sqz(2);
    st.sqz(2) = single(P.b_q(3))*e_n - single(P.a_q(3))*st.sq;
else
    % cap tich phan Euler tien (v') / Euler lui (qv') - lech pha ~1 do tai 50 Hz
    wTs = single(P.w0*P.Ts);
    st.sd = st.sd + wTs*(single(P.k_sogi)*(e_n - st.sd) - st.sq);
    st.sq = st.sq + wTs*st.sd;
end

% ---- 3. PLL: Park -> e_q/e_d -> PI (Euler lui, tr. 47) -> NCO ----
% Goc dang luu (truoc khi NCO cap nhat) la goc khop voi mau e_n(k): PLL khoa sao cho e_q = 0 voi goc nay.
% Vi vay dong dat dung sin cua CHINH goc nay; neu dung goc sau cap nhat, i_s* se som pha w*Ts = 0,9 do.
c = cos(2*pi*st.th);  s = sin(2*pi*st.th);             % C2000: __cospuf32 / __sinpuf32 (TMU)
sin_th = s;
e_q = st.sd*c + st.sq*s;
e_d = max(st.sd*s - st.sq*c, single(0.05));
err = e_q/e_d;
st.pi = min(max(st.pi + single(P.kip)*err, -single(P.dwmax)), single(P.dwmax));
dw  = min(max(single(P.kpp)*err + st.pi, -single(P.dwmax)), single(P.dwmax));
st.f  = single(P.f0) + dw;                                            % omega(k) = omega* + y(k)
st.th = st.th + single(P.Ts*P.F_b)*st.f;                              % theta(k) = theta(k-1) + Ts*omega(k)
if st.th >= 1, st.th = st.th - 1; end

% ---- 4. Loc Notch 100 Hz tren u_dc (Tustin prewarp, DF-II chuyen vi) ----
yN = single(P.b_n(1))*udc + st.nt(1);
st.nt(1) = single(P.b_n(2))*udc - single(P.a_n(2))*yN + st.nt(2);
st.nt(2) = single(P.b_n(3))*udc - single(P.a_n(3))*yN;
udc_f = udc + single(P.sw_notch)*(yN - udc);

% ---- 5. Trinh tu: cho phep dieu khien tai t_en, u_dc* tang doc ----
en = t >= P.t_en;
vref = single(min(P.vref1, P.vref0 + (P.vref1 - P.vref0)*max(t - P.t_en, 0)/P.t_ramp));
if ~en
    % PWM khoa: xoa trang thai cac bo dieu chinh (PLL van chay)
    st.vi = single(0); st.x1 = single(0); st.x2 = single(0); st.pr(:) = 0;
    cmp = [0 0 0];
    dbg = [0 0 2*pi*double(st.th) double(st.f)*P.F_b 0 double(vref)*P.Udc_b 0 double(udc_f)*P.Udc_b];
    return
end

% ---- 6. PI dien ap (Euler lui, tr. 45-46) + chong bao hoa kieu clamping ----
ev = vref - udc_f;
up = single(P.kpv)*ev;
vi_new = st.vi + single(P.kiv)*ev;
Im = up + vi_new;
if Im > P.im_max
    Im = single(P.im_max);
elseif Im < 0
    Im = single(0);
else
    st.vi = vi_new;                                    % chi tich phan khi chua bao hoa
end
i_ref = Im*sin_th;                                     % pu I_b

% ---- 7. PR dong dien ----
ei = i_ref - i_s;
if P.pr_method == 1
    % Hai khau tich phan (tr. 9): v = Ts/(1-z^-1) u, v_pre = z^-1 v, w = Ts/(1-z^-1) v_pre
    % u = kr*e - 2*wrc*v_pre - w1^2*w ; y = kp*e + cos(th_d) v_pre - w1 sin(th_d) w
    % (bien x2 = w1*w de cac trang thai cung bac do lon)
    v_pre = st.x1;
    st.x2 = st.x2 + single(P.w1*P.Ts)*v_pre;
    u     = single(P.kr)*ei - single(2*P.wrc)*v_pre - single(P.w1)*st.x2;
    st.x1 = st.x1 + single(P.Ts)*u;
    uL = single(P.kp)*ei + single(cos(P.thd))*v_pre - single(sin(P.thd))*st.x2;
else
    % Tustin prewarp tai w1 (DF-II chuyen vi)
    uL = single(P.b_pr(1))*ei + st.pr(1);
    st.pr(1) = single(P.b_pr(2))*ei - single(P.a_pr(2))*uL + st.pr(2);
    st.pr(2) = single(P.b_pr(3))*ei - single(P.a_pr(3))*uL;
end

% ---- 8. Feedforward e_n, chia u_dc, he so dieu che -> so dem so sanh ----
us = single(P.sw_ff)*e_n - uL;                         % pu U_b
m  = us*single(P.U_b/P.Udc_b)/max(udc, single(P.udc_min));
m  = min(max(m, single(-1)), single(1));
cmpa = round((1 + double(m))/2*P.TBPRD);              % out = in * period (tr. 43)
cmpb = round((1 - double(m))/2*P.TBPRD);
cmp = [cmpa cmpb 1];
dbg = [double(i_ref)*P.I_b double(Im)*P.I_b 2*pi*double(st.th) double(st.f)*P.F_b double(m) ...
       double(vref)*P.Udc_b double(us)*P.U_b double(udc_f)*P.Udc_b];
end
