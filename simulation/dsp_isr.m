function [cmp, dbg] = dsp_isr(adc, vl, P)
%DSP_ISR  Ngat ADC (ADCINT, SOC tai CTR = 0) cua bo dieu khien so - goi moi T_s = 50 us.
%   Vong dong dien (PR + khu hai bac 3, 5, 7) va SOGI-PLL. Vong ap chay rieng moi T_v = 1 ms (dsp_vloop.m),
%   ket qua I_m* cua no duoc giu nguyen giua hai lan cap nhat.
%   Viet theo phong cach C tren DSP (TMS320F28379D, float32), theo tai lieu "Digital PE":
%     ADC 12 bit -> chuan hoa (-1, 1) -> thuat toan -> he so dieu che -> so dem so sanh PWM
%   Moi bien trang thai deu o dang tuong doi (pu): dong theo I_b, ap luoi theo U_b,
%   ap DC theo Udc_b, tan so theo F_b, goc theo 2*pi (theta_pu thuoc [0, 1)).
%
%   adc : [i_s e_n u_dc] - ma ADC 0..4095 (i_s, e_n luong cuc, offset 2048; u_dc don cuc)
%   vl  : [I_m* en u_dc* u_dc,f] - dau ra vong ap (pu), tu dsp_vloop.m
%   P   : he so da chuan hoa (dsp_par.m)
%   cmp : [CMPA CMPB EN] - gia tri so sanh cho nhanh a, b (0..TBPRD) va cho phep xung
%         (duoc nap vao thanh ghi o chu ky sau -> tre tinh toan z^-1)
%   dbg : [i_s* I_m* theta f m u_dc* u_s* u_dc,f] - don vi vat ly, de quan sat
%#codegen
persistent st
if isempty(st)
    z  = single(0);
    st = struct('pr', zeros(1, 2, 'single'), ...        % PR Tustin (DF-II chuyen vi)
                'hc', zeros(3, 2, 'single'), ...        % khu hai bac 3, 5, 7 (moi hang mot biquad)
                'sd', z, 'sq', z, ...                   % SOGI: v', qv'
                'sdz', zeros(1, 2, 'single'), 'sqz', zeros(1, 2, 'single'), ...   % SOGI Tustin (DF-II chuyen vi)
                'pi', z, 'ep1', z, 'th', z, 'f', single(P.f0), ...  % PLL: dau ra PI, e(k-1), goc (pu), tan so (pu)
                'sd1', z, 'on', false);                 % v'(k-1) cua SOGI, co da cho phep PWM o mau truoc
end
sd_old = st.sd;                                        % v'(k-1) - dung de nap truoc PR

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

% ---- 4. Lenh tu vong ap (cap nhat moi T_v, giu nguyen giua hai lan) ----
Im = single(vl(1));  en = vl(2) > 0.5;
if ~en
    % PWM khoa: xoa trang thai cac bo dieu chinh dong (PLL van chay)
    st.pr(:) = 0;  st.hc(:) = 0;  st.on = false;
    cmp = [0 0 0];
    dbg = [0 0 2*pi*double(st.th) double(st.f)*P.F_b 0 vl(3)*P.Udc_b 0 vl(4)*P.Udc_b];
    return
end
i_ref = Im*sin_th;                                     % pu I_b

% ---- 5. PR dong dien + khu hai bac 3, 5, 7 (Tustin, cac biquad DF-II chuyen vi mac song song) ----
% Khoi dong khong giat (bumpless): o mau dau tien sau khi cho phep PWM, nap trang thai PR sao cho dao dong
% tu do cua no bang -e_n (lay tu SOGI: v'(k), v'(k-1)) -> u_s* = e_n ngay tu dau, thay vi tang tu 0.
% Voi DF-II chuyen vi va dau vao 0: y(k) = s1, y(k+1) = -a2 y(k) + s2 -> s1 = y(k), s2 = -a3 y(k-1).
if ~st.on
    if P.sw_pre
        st.pr(1) = -st.sd;
        st.pr(2) = single(P.a_pr(3))*sd_old;
    end
    st.on = true;
end
ei = i_ref - i_s;
uL = single(P.b_pr(1))*ei + st.pr(1);
st.pr(1) = single(P.b_pr(2))*ei - single(P.a_pr(2))*uL + st.pr(2);
st.pr(2) = single(P.b_pr(3))*ei - single(P.a_pr(3))*uL;
uH = single(0);
for j = 1:3
    y = single(P.b_hc(j, 1))*ei + st.hc(j, 1);
    st.hc(j, 1) = single(P.b_hc(j, 2))*ei - single(P.a_hc(j, 2))*y + st.hc(j, 2);
    st.hc(j, 2) = single(P.b_hc(j, 3))*ei - single(P.a_hc(j, 3))*y;
    uH = uH + y;
end
uL = uL + single(P.sw_hc)*uH;

% ---- 6. (Feedforward e_n, tat khi sw_ff = 0), chia u_dc, he so dieu che -> so dem so sanh ----
us = single(P.sw_ff)*e_n - uL;                         % pu U_b
m  = us*single(P.U_b/P.Udc_b)/max(udc, single(P.udc_min));
m  = min(max(m, single(-1)), single(1));
cmpa = round((1 + double(m))/2*P.TBPRD);              % out = in * period (tr. 43)
cmpb = round((1 - double(m))/2*P.TBPRD);
cmp = [cmpa cmpb 1];
dbg = [double(i_ref)*P.I_b double(Im)*P.I_b 2*pi*double(st.th) double(st.f)*P.F_b double(m) ...
       vl(3)*P.Udc_b double(us)*P.U_b vl(4)*P.Udc_b];
end
