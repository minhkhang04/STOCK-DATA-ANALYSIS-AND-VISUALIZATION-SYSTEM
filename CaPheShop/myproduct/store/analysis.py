import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
#Phân tích giới tính người dùng 
# #Giải thuật Tiền xử lý dữ liệu:

# Mã hóa giới tính: Male → 0, Female → 2.

# Chuyển đổi dữ liệu sang kiểu số, loại bỏ giá trị lỗi.

# Huấn luyện mô hình:

# Sử dụng Linear Regression để dự đoán số lượng mua từ giới tính.

# Phân tích hệ số hồi quy:

# Nếu coef > 0: Nữ mua nhiều hơn.

# Nếu coef < 0: Nam mua nhiều hơn.

# Trả về kết quả:

# Gồm: hệ số, sai số, độ chính xác, và kết luận cuối cùng.

def analyze_gender_by_regression2(df, test_size=0.2, random_state=42):
    try:
        # 1. Kiểm tra xem các cột cần thiết có trong DataFrame hay không
        required_columns = ['SELL_CATEGORY', 'QUANTITY']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return {'error': f"Thiếu các cột trong DataFrame: {missing_columns}"}

        # 2. Tạo bản sao của DataFrame để tránh sửa đổi dữ liệu gốc
        df = df.copy()

        # 3. Xử lý cột SELL_CATEGORY (giới tính)
        if df['SELL_CATEGORY'].dtype == 'object':
            # Ánh xạ giá trị 'Male' -> 0, 'Female' -> 2
            df['SELL_CATEGORY'] = df['SELL_CATEGORY'].map({'Male': 0, 'Female': 2}).fillna(df['SELL_CATEGORY'])
            # Chuyển các giá trị còn lại về số, nếu có lỗi thì thành NaN
            df['SELL_CATEGORY'] = pd.to_numeric(df['SELL_CATEGORY'], errors='coerce')
            if df['SELL_CATEGORY'].isna().any():
                return {'error': "Có giá trị không hợp lệ trong SELL_CATEGORY"}

        # 4. Đảm bảo cột QUANTITY là kiểu số
        df['QUANTITY'] = pd.to_numeric(df['QUANTITY'], errors='coerce')
        if df['QUANTITY'].isna().any():
            return {'error': "Có giá trị không hợp lệ trong QUANTITY"}

        # 5. Loại bỏ các dòng chứa giá trị thiếu trong 2 cột cần thiết
        df = df[['SELL_CATEGORY', 'QUANTITY']].dropna()

        # 6. Chuẩn bị dữ liệu huấn luyện
        X = df[['SELL_CATEGORY']]  # Đầu vào: giới tính
        y = df['QUANTITY']         # Đầu ra: số lượng mua

        # 7. Chia tập dữ liệu thành tập huấn luyện và tập kiểm thử
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state)

        # 8. Huấn luyện mô hình hồi quy tuyến tính
        model = LinearRegression()
        model.fit(X_train, y_train)

        # 9. Dự đoán và đánh giá mô hình
        y_pred = model.predict(X_test)#giá trị dự đoán
        mse = mean_squared_error(y_test, y_pred)#sai lệch trung bình
        r2 = r2_score(y_test, y_pred)#Hẹ số xác định

        intercept = model.intercept_#hệ số chặn
        coef = model.coef_[0]

        # 10. Trả về kết quả phân tích
        result = {
            'intercept': round(intercept, 3),  # Hệ số chặn
            'coef': round(coef, 3),            # Hệ số hồi quy
            'mse': round(mse, 3),              # Sai số trung bình bình phương
            'r2': round(r2, 3),                # Độ phù hợp mô hình
            'conclusion': "Nhóm Nữ (SELL_CATEGORY=2) mua nhiều hơn nhóm Nam (SELL_CATEGORY=0)"
                          if coef > 0 else
                          "Nhóm Nam mua nhiều hơn nhóm Nữ"
        }

        return result
    except Exception as e:
        return {'error': f"Lỗi khi phân tích: {str(e)}"}


 #  Co giãn giá theo hàng tháng 
def calculate_price_elasticity_by_month(store_df):
    """
    Tính co giãn giá (Price Elasticity) theo từng tháng từ store_df.
    """
    df = store_df.copy()

    # Chuyển CALENDAR_DATE về dạng datetime
    df['CALENDAR_DATE'] = pd.to_datetime(df['CALENDAR_DATE'], format='%m/%d/%y')

    # Tạo cột YEAR_MONTH để phân nhóm theo từng tháng
    df['YEAR_MONTH'] = df['CALENDAR_DATE'].dt.to_period('M').astype(str)

    # Gộp dữ liệu theo YEAR_MONTH
    monthly_df = df.groupby('YEAR_MONTH').agg({
        'PRICE': 'mean',
        'QUANTITY': 'sum'
    }).reset_index()

    # # Tính % thay đổi
    # monthly_df['%ΔPRICE'] = monthly_df['PRICE'].pct_change() * 100
    # monthly_df['%ΔQUANTITY'] = monthly_df['QUANTITY'].pct_change() * 100

    # # Tính Price Elasticity
    # monthly_df['PRICE_ELASTICITY'] = monthly_df['%ΔQUANTITY'] / monthly_df['%ΔPRICE']

    # Thêm cột doanh thu
    monthly_df['REVENUE'] = monthly_df['PRICE'] * monthly_df['QUANTITY']

    # monthly_df = monthly_df.rename(columns={
    # # '%ΔPRICE': 'delta_price',
    # # '%ΔQUANTITY': 'delta_quantity',
    # 'PRICE_ELASTICITY': 'price_elasticity'
    # })


    return monthly_df



#Yếu tố ảnh hưởng đến doanh
def analyze_factors_affecting_revenue(store_df, calendar_df, sell_id_df):
    store_df = store_df.copy()
    sell_id_df = sell_id_df.copy()

    store_df['CALENDAR_DATE'] = pd.to_datetime(store_df['CALENDAR_DATE'], format='%m/%d/%y', errors='coerce')
    sell_id_df['CALENDAR_DATE'] = pd.to_datetime(sell_id_df['CALENDAR_DATE'], format='%m/%d/%y', errors='coerce')

    df = store_df.merge(calendar_df, on=['SELL_ID', 'SELL_CATEGORY'], how='left')
    df = df.merge(sell_id_df, on='CALENDAR_DATE', how='left')

    df['DOANH_THU'] = df['PRICE'] * df['QUANTITY']

    for col in ['PRICE', 'QUANTITY', 'AVERAGE_TEMPERATURE']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    for col in ['IS_WEEKEND', 'IS_SCHOOLBREAK', 'IS_OUTDOOR', 'YEAR']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

    df['HOLIDAY'] = df['HOLIDAY'].fillna('No Holiday')

    df = pd.get_dummies(df, columns=['HOLIDAY', 'SELL_CATEGORY'], drop_first=True)

    # features = ['PRICE', 'IS_WEEKEND', 'IS_SCHOOLBREAK', 'AVERAGE_TEMPERATURE', 'IS_OUTDOOR'] + \
    #            [col for col in df.columns if col.startswith('HOLIDAY_') or col.startswith('SELL_CATEGORY_')]

    features = ['PRICE', 'IS_WEEKEND', 'IS_SCHOOLBREAK', 'AVERAGE_TEMPERATURE', 'IS_OUTDOOR']
    X = df[features]
    y = df['DOANH_THU']

    combined = pd.concat([X, y], axis=1).dropna()#gop x,y và xóa dữ liệu
    X = combined[features]
    y = combined['DOANH_THU']

    bool_cols = X.select_dtypes(include='bool').columns
    X[bool_cols] = X[bool_cols].astype(int)

    X = X.astype(float)
    y = y.astype(float)

    X = sm.add_constant(X)#thêm hệ số chặn

    model = sm.OLS(y, X).fit()#gọi hồi quy đa biến

    coef_df = model.params.reset_index()
    coef_df.columns = ['YeuTo', 'HeSo']
    coef_df = coef_df.sort_values(by='HeSo', key=abs, ascending=False)

    plt.figure(figsize=(12,6))
    sns.barplot(data=coef_df[1:11], x='YeuTo', y='HeSo')
    plt.xticks(rotation=45, ha='right')
    plt.title("Hệ số ảnh hưởng đến Doanh thu (Top 10)")
    plt.tight_layout()
    plt.savefig('static/revenue_analysis.png')  # Lưu ảnh để render trên template

    return coef_df.to_dict(orient='records')

# Phân tích giá bán tối ưu sản phẩm
def find_optimal_price_and_data(df_product):
    df_product = df_product.copy()
    df_product['PRICE_SQ'] = df_product['PRICE'] ** 2#tạo cột price_SQ mới

    X = df_product[['PRICE', 'PRICE_SQ']]
    X = sm.add_constant(X)
    y = df_product['QUANTITY']
    model = sm.OLS(y, X).fit()

    a = model.params['PRICE_SQ']
    b = model.params['PRICE']

    # Tính giá tối ưu nếu parabol úp xuống
    if a < 0:
        optimal_price = -b / (2 * a)
    else:
        optimal_price = df_product['PRICE'].mean()

    # Tạo dữ liệu cho biểu đồ
    price_range = np.linspace(df_product['PRICE'].min(), df_product['PRICE'].max(), 100)
    df_pred = pd.DataFrame({'PRICE': price_range})
    df_pred['PRICE_SQ'] = df_pred['PRICE'] ** 2
    df_pred = sm.add_constant(df_pred)
    demand_pred = model.predict(df_pred)
    profit_pred = price_range * demand_pred

    # Trả về dict dữ liệu để frontend vẽ biểu đồ
    return {
        'SELL_ID': df_product['SELL_ID'].iloc[0],
        'optimal_price': round(optimal_price, 2),
        'price_range': price_range.tolist(),
        'demand_pred': demand_pred.tolist(),
        'profit_pred': profit_pred.tolist(),
        'real_prices': df_product['PRICE'].tolist(),
        'real_quantities': df_product['QUANTITY'].tolist()
    }




 # Phân tích xu hướng giá theo từng sản phẩm
def phan_tich_xu_huong_gia_theo_san_pham(df):
    """
    Trả về kết quả phân tích xu hướng giá theo thời gian cho từng sản phẩm (SELL_ID).
    """
    df['CALENDAR_DATE'] = pd.to_datetime(df['CALENDAR_DATE'], errors='coerce')
    df = df.dropna(subset=['CALENDAR_DATE', 'PRICE', 'SELL_ID'])

    # Thêm đặc trưng thời gian
    df['MONTH'] = df['CALENDAR_DATE'].dt.month
    df['WEEKDAY'] = df['CALENDAR_DATE'].dt.weekday
    df['DAY_NUM'] = df['CALENDAR_DATE'].astype('int64') // 10**9

    result_dict = {}

    for sell_id, group in df.groupby('SELL_ID'):
        if group['PRICE'].nunique() < 2:
            continue  # Bỏ qua sản phẩm không có đủ dữ liệu để phân tích

        X = group[['DAY_NUM', 'MONTH', 'WEEKDAY']]
        X = sm.add_constant(X)
        y = group['PRICE']

        try:
            model = sm.OLS(y, X).fit()
            coef_day = model.params['DAY_NUM']
            p_day = model.pvalues['DAY_NUM']

            if p_day < 0.05:
                trend = "tăng" if coef_day > 0 else "giảm"
                trend_text = f"Giá có xu hướng {trend} theo thời gian (hệ số: {coef_day:.6f}, p-value: {p_day:.4f})"
            else:
                trend_text = "Không có xu hướng rõ ràng theo thời gian (p > 0.05)"

            df_daily_price = group.groupby('CALENDAR_DATE')['PRICE'].mean().reset_index()

            result_dict[sell_id] = {
                'trend_text': trend_text,
                'coef_day': round(coef_day, 6),
                'p_day': round(p_day, 4),
                'daily_price_data': {
                    'dates': df_daily_price['CALENDAR_DATE'].dt.strftime('%Y-%m-%d').tolist(),
                    'prices': df_daily_price['PRICE'].round(2).tolist()
                }
            }
        except Exception as e:
            result_dict[sell_id] = {'error': str(e)}

    return result_dict


# Yếu tố nhạy cảm với giá
def analyze_sales_trends(df):
    result = {}

    # --- TẠO BIẾN BÁN CHẠY ---
    threshold = df['QUANTITY'].median()
    df['IS_BESTSELLER'] = (df['QUANTITY'] > threshold).astype(int)

    # --- XỬ LÝ CỘT THỜI GIAN (NẾU CÓ) ---
    date_column = None
    for col in df.columns:
        if df[col].dtype in ['datetime64[ns]', 'object'] and pd.to_datetime(df[col], errors='coerce').notna().any():
            date_column = col
            break
    if date_column:
        df[date_column] = pd.to_datetime(df[date_column])
        labels = df[date_column].dt.strftime('%Y-%m-%d').tolist()
    else:
        labels = df.index.astype(str).tolist()  # Sử dụng index nếu không có cột thời gian

    # --- PHÂN TÍCH NHIỆT ĐỘ VÀ SỐ LƯỢNG BÁN ---
    result['temp_quantity_stats'] = {
        'labels': labels,
        'temperatures': df['AVERAGE_TEMPERATURE'].tolist(),
        'quantities': df['QUANTITY'].tolist()
    }

    # --- PHÂN TÍCH NGÀY LỄ ---
    holiday_counts = df['HOLIDAY'].value_counts(normalize=True)
    result['holiday_ratio'] = {
        'labels': holiday_counts.index.tolist(),
        'values': (holiday_counts * 100).tolist()  # Chuyển sang phần trăm
    }

    quantity_by_holiday = df.groupby('HOLIDAY')['QUANTITY'].sum()
    result['quantity_stats_by_holiday'] = {
        'labels': quantity_by_holiday.index.tolist(),
        'quantities': quantity_by_holiday.tolist()
    }

    bestseller_rate_by_holiday = df.groupby('HOLIDAY')['IS_BESTSELLER'].mean()
    result['bestseller_rate_by_holiday'] = {
        'labels': bestseller_rate_by_holiday.index.tolist(),
        'rates': (bestseller_rate_by_holiday * 100).tolist()  # Chuyển sang phần trăm
    }

    # --- HỒI QUY TUYẾN TÍNH ĐA BIẾN ---
    X_linear = df[['PRICE', 'AVERAGE_TEMPERATURE', 'IS_WEEKEND', 'HOLIDAY', 'IS_OUTDOOR']]
    X_linear = sm.add_constant(X_linear)
    y_linear = df['QUANTITY']

    data_for_regression = pd.concat([X_linear, y_linear], axis=1)
    data_clean = data_for_regression.dropna()

    if len(data_clean) == 0:
        result['regression_summary'] = {
            'labels': labels,
            'actual': [],
            'predicted': [],
            'error': "Lỗi: Dữ liệu sau khi dropna bị rỗng! Vui lòng kiểm tra lại dữ liệu gốc."
        }
    else:
        X_linear_clean = data_clean[X_linear.columns]
        y_linear_clean = data_clean[y_linear.name]

        X_linear_clean = X_linear_clean.select_dtypes(include=[np.number])
        y_linear_clean = y_linear_clean.astype(float)

        model_linear = sm.OLS(y_linear_clean, X_linear_clean).fit()
        predicted = model_linear.predict(X_linear_clean).tolist()
        result['regression_summary'] = {
            'labels': labels[:len(y_linear_clean)],  # Giới hạn theo số lượng dữ liệu sạch
            'actual': y_linear_clean.tolist(),
            'predicted': predicted
        }

    return result

