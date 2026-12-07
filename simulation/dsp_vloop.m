function vl = dsp_vloop(adc, t, P)
%DSP_VLOOP  Vong dieu chinh dien ap - goi moi T_v = 1 ms (CPU timer, hoac moi 20 lan ngat ADC).
%   Doc mau u_dc moi nhat cua ADC, loc Notch 100 Hz (tat khi sw_notch = 0), PI Tustin dang gia so voi
%   chu ky T_v, gioi han I_m* trong [-I_max, I_max] (am = nghich luu) va chong bao hoa tich phan.
%   adc : [i_s e_n u_dc] - ma ADC (chi dung u_dc)
%   t   : thoi gian (s) - trinh tu khoi dong: cho phep dieu khien tai t_en, u_dc* tang doc
%   vl  : [I_m* en u_dc* u_dc,f] (pu), duoc giu nguyen den lan goi sau
%#codegen
persistent st
if isempty(st)
    z  = single(0);
    st = struct('vi', z, 'ev1', z, 'nt', zeros(1, 2, 'single'));
end
udc = single(adc(3)/4096);                             % pu Udc_b

% ---- Loc Notch 100 Hz tren u_dc (Tustin voi T_v, DF-II chuyen vi; tat khi sw_notch = 0) ----
yN = single(P.b_n(1))*udc + st.nt(1);
st.nt(1) = single(P.b_n(2))*udc - single(P.a_n(2))*yN + st.nt(2);
st.nt(2) = single(P.b_n(3))*udc - single(P.a_n(3))*yN;
udc_f = udc + single(P.sw_notch)*(yN - udc);

% ---- Trinh tu: cho phep dieu khien tai t_en, u_dc* tang doc ----
en = t >= P.t_en - 1e-9;
vref = single(min(P.vref1, P.vref0 + (P.vref1 - P.vref0)*max(t - P.t_en, 0)/P.t_ramp));
if ~en
    st.vi = single(0); st.ev1 = single(0);
    vl = [0 0 double(vref) double(udc_f)];
    return
end

% ---- PI dien ap (Tustin dang gia so voi T_v, Digital PE tr. 6) ----
% I_m*(k) = I_m*(k-1) + kp (e_k - e_k-1) + ki Tv/2 (e_k + e_k-1); luu gia tri DA gioi han -> chong bao hoa
ev = vref - udc_f;
Im = st.vi + single(P.kpv)*(ev - st.ev1) + single(0.5*P.kiv)*(ev + st.ev1);
Im = min(max(Im, single(-P.im_max)), single(P.im_max));   % I_m* < 0: nghich luu
st.vi = Im;  st.ev1 = ev;
vl = [double(Im) 1 double(vref) double(udc_f)];
end
