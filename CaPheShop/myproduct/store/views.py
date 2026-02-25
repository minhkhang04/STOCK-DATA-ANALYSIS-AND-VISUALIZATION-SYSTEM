from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import pandas as pd
from .analysis import*
import uuid
import numpy as np
import json


# Biến lưu tạm kết quả phân tích (nếu muốn lưu lâu dài hãy dùng database)
analysis_results = {}

def home(request):
    return render(request, 'base.html')

def read_csv_files(calendar_file, store_file, sell_file):
    try:
        calendar_df = pd.read_csv(calendar_file)
        store_df = pd.read_csv(store_file)
        sell_df = pd.read_csv(sell_file)
        return calendar_df, store_df, sell_df
    except Exception as e:
        print(f"Error reading CSV files: {e}")
        return None, None, None



def convert_numpy_types(obj):
    if isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(i) for i in obj]
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (bool, np.bool_)):  # Xử lý cả bool và numpy.bool
        return bool(obj)
    else:
        return obj
    
def analysis_view(request):
    calendar_data = store_data = sell_data = error = None
    analysis_result_summary = None

    if request.method == 'POST':
        calendar_file = request.FILES.get('calendar_file')
        store_file = request.FILES.get('store_file')
        sell_file = request.FILES.get('sell_file')

        if not all([calendar_file, store_file, sell_file]):
            error = "Vui lòng tải đủ 3 file CSV!"
        else:
            calendar_df, store_df, sell_df = read_csv_files(calendar_file, store_file, sell_file)

            if calendar_df is not None and store_df is not None and sell_df is not None:
                calendar_data = calendar_df.head().to_html(classes='table table-bordered')
                store_data = store_df.head().to_html(classes='table table-bordered')
                sell_data = sell_df.head().to_html(classes='table table-bordered')

                 # Gộp dữ liệu như bạn đang làm cua phan tich gia theo trend
                df_temp = store_df.merge(sell_df, on='CALENDAR_DATE', how='left')
                df_final = df_temp.merge(calendar_df, on='SELL_ID', how='left')

                # Gọi hàm phân tích xu hướng bán hàng (đã chuyển đổi)
                price_sales_result = analyze_sales_trends(df_final)

                # Gọi hàm phân tích xu hướng bán hàng
                price_sales_result = analyze_sales_trends(df_final)

                # Ví dụ có nhiều kết quả phân tích khác nhau
                gender_result = analyze_gender_by_regression2(store_df)
                elasticity_result = calculate_price_elasticity_by_month(store_df).to_dict(orient='records')
                revenue_result = analyze_factors_affecting_revenue(store_df, calendar_df, sell_df)
                price_sales_result = convert_numpy_types(price_sales_result)
                
                # Phân tích giá tối ưu từng sản phẩm
                optimal_price_results = []
                for sell_id, group_df in store_df.groupby('SELL_ID'):
                    data = find_optimal_price_and_data(group_df)
                    optimal_price_results.append(data)




               # Phân tích xu hướng giá theo từng sản phẩm
                price_trend_by_product = phan_tich_xu_huong_gia_theo_san_pham(store_df)
                price_trend_by_product = convert_numpy_types(price_trend_by_product)


               
                # Chuyển đổi dữ liệu để lưu vào session
                optimal_price_results = convert_numpy_types(optimal_price_results)
                
               
                # Lưu vào session để dùng cho trang chi tiết
                request.session['analysis_results'] = {
                    'gender': gender_result,
                    'elasticity': elasticity_result,
                    'revenue': revenue_result,
                    'optimal_price_analysis': optimal_price_results,
                    'price_sales_trend':price_sales_result,
                    'price_trend_by_product': price_trend_by_product,

                   
                }

                # Dữ liệu tóm tắt để hiển thị danh sách
                analysis_result_summary = [
                    {'key': 'gender', 'title': 'Phân tích giới tính thông qua việc mua hàng'},
                    {'key': 'elasticity', 'title': 'Thống kê thay đôi về giá theo hàng tháng'},
                    {'key': 'revenue', 'title': 'Phân tích yếu tố ảnh hưởng đến doanh thu'},
                    {'key': 'optimal_price_analysis', 'title': 'Phân tích giá tối ưu cho từng sản phẩm'},
                    {'key': 'price_sales_trend', 'title': 'Phân tích yếu tố nhạy cảm với giá'},
                    {'key': 'price_trend_by_product', 'title': 'Xu hướng giá theo từng sản phẩm'},
                    

                    
                ]

            else:
                error = "Lỗi khi đọc file. Vui lòng kiểm tra định dạng file."

    return render(request, 'analysis.html', {
        'calendar_data': calendar_data,
        'store_data': store_data,
        'sell_data': sell_data,
        'error': error,
        'analysis_result_summary': analysis_result_summary,
    })



def analysis_detail_view(request, analysis_key):
    analysis_results = request.session.get('analysis_results', {})
    result = analysis_results.get(analysis_key)

    if not result:
        return render(request, 'analysis_detail.html', {'error': 'Không tìm thấy kết quả phân tích.'})

    # Chọn file HTML phù hợp theo analysis_key
    template_map = {
        'gender': 'analysis_detail.html',
        'elasticity': 'analysis_elasticity.html',
        'revenue': 'test.html',
        'optimal_price_analysis': 'analysis_optimal_price.html',
        'price_sales_trend':'analysis_sales_trend.html',
        'price_trend_by_product': 'analysis_price_trend_by_product.html',

    }

    template_name = template_map.get(analysis_key, 'analysis_detail.html')

    return render(request, template_name, {'result': result, 'analysis_key': analysis_key})
