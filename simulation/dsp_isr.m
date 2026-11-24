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
    st = struct('vi', z, 'ev1', z, ...                 % PI ap Tustin dang gia so: I_m*(k-1), e(k-1)
                'pr', zeros(1, 2, 'single'), ...        % PR Tustin (DF-II chuyen vi)
                'nt', zeros(1, 2, 'single'), ...        % Notch (DF-II chuyen vi)
                'sd', z, 'sq', z, ...                   % SOGI: v', qv'
                'sdz', zeros(1, 2, 'single'), 'sqz', zeros(1, 2, 'single'), ...   % SOGI Tustin (DF-II chuyen vi)
                'pi', z, 'ep1', z, 'th', z, 'f', single(P.f0));   % PLL: dau ra PI, e(k-1), goc (pu), tan so (pu)
end
k = k + 1;
t = k*P.Ts;

% ---- 1. Chuan hoa ADC (tr. 44): luong cuc out = (in - 2048)/2^12*2, don cuc out = in/2^12 ----
i_s = single((adc(1) - 2048)/4096*2);                  % pu I_b
e_n = single((adc(2) - 2048)/4096*2);                  % pu U_b
udc = single(adc(3)/4096);                             % pu Udc_b

% ---- 2. SOGI (Tustin, 2 biquad DF-II chuyen vi) ----
st.sd = single(P.b_d(1))*e_n + st.sdz(1);
st.sdz(1) = single(P.b_d(2))*e_n - single(P.a_d(2))*st.sd + st.sdz(2);
st.sdz(2) = single(P.b_d(3))*e_n - single(P.a_d(3))*st.sd;
st.sq = single(P.b_q(1))*e_n + st.sqz(1);
st.sqz(1) = single(P.b_q(2))*e_n - single(P.a_q(2))*st.sq + st.sqz(2);
st.sqz(2) = single(P.b_q(3))*e_n - single(P.a_q(3))*st.sq;

% ---- 3. PLL: Park -> e_q/e_d -> PI (Tustin) -> NCO (tich phan Tustin) ----
% Goc dang luu (truoc khi NCO cap nhat) la goc khop voi mau e_n(k): PLL khoa sao cho e_q = 0 voi goc nay.
% Vi vay dong dat dung sin cua CHINH goc nay; neu dung goc sau cap nhat, i_s* se som pha w*Ts = 0,9 do.
c = cos(2*pi*st.th);  s = sin(2*pi*st.th);             % C2000: __cospuf32 / __sinpuf32 (TMU)
sin_th = s;
e_q = st.sd*c + st.sq*s;
e_d = max(st.sd*s - st.sq*c, single(0.05));
err = e_q/e_d;
% PI Tustin dang gia so: y(k) = y(k-1) + kp (e_k - e_k-1) + ki Ts/2 (e_k + e_k-1), gioi han y
st.pi = st.pi + single(P.kpp)*(err - st.ep1) + single(0.5*P.kip)*(err + st.ep1);
st.pi = min(max(st.pi, -single(P.dwmax)), single(P.dwmax));
st.ep1 = err;
f_old = st.f;
st.f  = single(P.f0) + st.pi;                                         % omega(k) = omega* + y(k)
st.th = st.th + single(0.5*P.Ts*P.F_b)*(st.f + f_old);                % theta(k) = theta(k-1) + Ts/2 (w_k + w_k-1)
if st.th >= 1, st.th = st.th - 1; end

% ---- 4. Loc Notch 100 Hz tren u_dc (Tustin, DF-II chuyen vi; tat khi sw_notch = 0) ----
yN = single(P.b_n(1))*udc + st.nt(1);
st.nt(1) = single(P.b_n(2))*udc - single(P.a_n(2))*yN + st.nt(2);
st.nt(2) = single(P.b_n(3))*udc - single(P.a_n(3))*yN;
udc_f = udc + single(P.sw_notch)*(yN - udc);

% ---- 5. Trinh tu: cho phep dieu khien tai t_en, u_dc* tang doc ----
en = t >= P.t_en;
vref = single(min(P.vref1, P.vref0 + (P.vref1 - P.vref0)*max(t - P.t_en, 0)/P.t_ramp));
if ~en
    % PWM khoa: xoa trang thai cac bo dieu chinh (PLL van chay)
    st.vi = single(0); st.ev1 = single(0); st.pr(:) = 0;
    cmp = [0 0 0];
    dbg = [0 0 2*pi*double(st.th) double(st.f)*P.F_b 0 double(vref)*P.Udc_b 0 double(udc_f)*P.Udc_b];
    return
end

% ---- 6. PI dien ap (Tustin dang gia so, Digital PE tr. 6) ----
% I_m*(k) = I_m*(k-1) + kp (e_k - e_k-1) + ki Ts/2 (e_k + e_k-1); luu gia tri DA gioi han -> chong bao hoa
ev = vref - udc_f;
Im = st.vi + single(P.kpv)*(ev - st.ev1) + single(0.5*P.kiv)*(ev + st.ev1);
Im = min(max(Im, single(0)), single(P.im_max));
st.vi = Im;  st.ev1 = ev;
i_ref = Im*sin_th;                                     % pu I_b

% ---- 7. PR dong dien (Tustin, biquad DF-II chuyen vi) ----
ei = i_ref - i_s;
uL = single(P.b_pr(1))*ei + st.pr(1);
st.pr(1) = single(P.b_pr(2))*ei - single(P.a_pr(2))*uL + st.pr(2);
st.pr(2) = single(P.b_pr(3))*ei - single(P.a_pr(3))*uL;

% ---- 8. (Feedforward e_n, tat khi sw_ff = 0), chia u_dc, he so dieu che -> so dem so sanh ----
us = single(P.sw_ff)*e_n - uL;                         % pu U_b
m  = us*single(P.U_b/P.Udc_b)/max(udc, single(P.udc_min));
m  = min(max(m, single(-1)), single(1));
cmpa = round((1 + double(m))/2*P.TBPRD);              % out = in * period (tr. 43)
cmpb = round((1 - double(m))/2*P.TBPRD);
cmp = [cmpa cmpb 1];
dbg = [double(i_ref)*P.I_b double(Im)*P.I_b 2*pi*double(st.th) double(st.f)*P.F_b double(m) ...
       double(vref)*P.Udc_b double(us)*P.U_b double(udc_f)*P.Udc_b];
end
