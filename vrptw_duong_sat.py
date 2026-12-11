import matplotlib.pyplot as plt
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model():
    """Khởi tạo dữ liệu đầu vào từ đề bài"""
    data = {}
    
    # Danh sách các ga (0 là ga xuất phát Hà Nội)
    data['stations'] = ['Hà Nội', 'Gia Lâm', 'Hải Dương', 'Phú Thái', 'Hải Phòng']
    
    # Tọa độ giả lập theo tuyến Hà Nội - Hải Phòng để vẽ biểu đồ minh họa
    data['coords'] = {
        0: (0, 2.0),     # Hà Nội
        1: (2.2, 2.8),   # Gia Lâm
        2: (5.5, 2.5),   # Hải Dương
        3: (8.0, 1.3),   # Phú Thái
        4: (10.5, 0.5)   # Hải Phòng
    }
    
    # Ma trận khoảng cách (km)
    # Vì vận tốc trung bình là 60 km/h nên 1 km di chuyển mất đúng 1 phút[cite: 1]
    data['distance_matrix'] = [
        [0, 40, 60, 70, 50],  # Hà Nội[cite: 1]
        [40, 0, 30, 60, 70],  # Gia Lâm[cite: 1]
        [60, 30, 0, 40, 60],  # Hải Dương[cite: 1]
        [70, 60, 40, 0, 30],  # Phú Thái[cite: 1]
        [50, 70, 60, 30, 0],  # Hải Phòng[cite: 1]
    ]
    
    # Khung giờ tiếp nhận (quy đổi ra số phút tính từ mốc xuất phát 08:00)[cite: 1]
    # 08:00 = 0 | 09:00 = 60 | 09:30 = 90 | 10:30 = 150 | 11:00 = 180 | 12:00 = 240
    data['time_windows'] = [
        (0, 240),    # Hà Nội: 08:00 - 12:00[cite: 1]
        (0, 90),     # Gia Lâm: 08:00 - 09:30[cite: 1]
        (60, 150),   # Hải Dương: 09:00 - 10:30[cite: 1]
        (90, 180),   # Phú Thái: 09:30 - 11:00[cite: 1]
        (90, 150),   # Hải Phòng: 09:30 - 10:30[cite: 1]
    ]
    
    # Thời gian phục vụ tại mỗi ga (phút)[cite: 1]
    data['service_times'] = [0, 10, 10, 10, 10]
    
    # Nhu cầu hàng hóa tại mỗi ga (tấn)[cite: 1]
    data['demands'] = [0, 300, 200, 300, 200]
    
    # Thông số đoàn tàu[cite: 1]
    data['vehicle_capacities'] = [600, 600]  # 2 đoàn tàu, sức chở 600 tấn/tàu[cite: 1]
    data['num_vehicles'] = 2
    data['depot'] = 0                        # Ga xuất phát: Hà Nội[cite: 1]
    
    return data

def format_time(minutes_from_8am):
    """Chuyển đổi số phút tính từ 08:00 sang định dạng HH:MM"""
    hours = 8 + (minutes_from_8am // 60)
    mins = minutes_from_8am % 60
    return f"{hours:02d}:{mins:02d}"

def plot_solution(data, routes, arrival_info, total_distance, total_cost):
    """Vẽ sơ đồ tuyến đường tối ưu bằng Matplotlib"""
    plt.figure(figsize=(11, 6), dpi=120)
    ax = plt.gca()
    ax.set_facecolor('#f8fafc')

    colors = ['#0284c7', '#e11d48']
    rads = [0.12, -0.15]

    for v_id, (r_nodes, r_dist, r_load) in enumerate(routes):
        color = colors[v_id]
        rad = rads[v_id]
        plt.plot([], [], color=color, linewidth=2.5,
                 label=f'Đoàn tàu {v_id + 1}: {r_dist} km | Tải trọng: {r_load}/600 tấn')

        for i in range(len(r_nodes) - 1):
            u, v = r_nodes[i], r_nodes[i+1]
            x1, y1 = data['coords'][u]
            x2, y2 = data['coords'][v]
            dist = data['distance_matrix'][u][v]

            ax.annotate("",
                        xy=(x2, y2), xycoords='data',
                        xytext=(x1, y1), textcoords='data',
                        arrowprops=dict(arrowstyle="-|>,head_length=0.8,head_width=0.5",
                                        color=color, lw=2.2,
                                        connectionstyle=f"arc3,rad={rad}",
                                        shrinkA=14, shrinkB=14))

            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            plt.text(mx - dy * rad * 0.55, my + dx * rad * 0.55, f"{dist} km",
                     color=color, fontsize=9.5, fontweight='bold',
                     ha='center', va='center',
                     bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor=color, alpha=0.9))

    for idx, (x, y) in data['coords'].items():
        if idx == data['depot']:
            plt.scatter(x, y, s=450, color='#f59e0b', edgecolors='#78350f', linewidth=2.5, marker='s', zorder=5)
            plt.text(x, y + 0.3, f"GA {data['stations'][idx].upper()}\n(Xuất phát: 08:00)",
                     fontsize=10, fontweight='bold', ha='center', va='bottom', color='#78350f',
                     bbox=dict(boxstyle='round,pad=0.3', facecolor='#fef3c7', edgecolor='#f59e0b'))
        else:
            plt.scatter(x, y, s=340, color='#1e293b', edgecolors='white', linewidth=2, zorder=5)
            plt.text(x, y + 0.25, f"Ga {data['stations'][idx]}", fontsize=10, fontweight='bold', ha='center', va='bottom')
            plt.text(x, y - 0.25, arrival_info[idx], fontsize=9, ha='center', va='top',
                     bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor='#cbd5e1'))

    plt.title(f"KẾT QUẢ ĐỊNH TUYẾN VẬN TẢI ĐƯỜNG SẮT (VRPTW)\nTổng quãng đường: {total_distance} km  |  Tổng chi phí: {total_cost:,.0f} VNĐ",
              fontsize=12.5, fontweight='bold', pad=15)
    plt.legend(loc='lower left', fontsize=10, frameon=True, facecolor='white')
    plt.xlim(-1.5, 12.0)
    plt.ylim(-0.6, 3.8)
    plt.grid(True, linestyle='--', alpha=0.4)
    plt.xticks([])
    plt.yticks([])
    plt.tight_layout()
    plt.show()

def solve_vrptw():
    data = create_data_model()
    manager = pywrapcp.RoutingIndexManager(len(data['distance_matrix']), data['num_vehicles'], data['depot'])
    routing = pywrapcp.RoutingModel(manager)

    # 1. Hàm mục tiêu: Tối thiểu hóa quãng đường (tương đương tối thiểu hóa chi phí nhiên liệu)[cite: 1]
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['distance_matrix'][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # 2. Ràng buộc tải trọng tối đa mỗi tàu (600 tấn)[cite: 1]
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(demand_callback_index, 0, data['vehicle_capacities'], True, 'Capacity')

    # 3. Ràng buộc thời gian (thời gian di chuyển + 10 phút phục vụ tại ga)[cite: 1]
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['distance_matrix'][from_node][to_node] + data['service_times'][from_node]

    time_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.AddDimension(time_callback_index, 240, 240, False, 'Time')
    time_dimension = routing.GetDimensionOrDie('Time')

    for location_idx, window in enumerate(data['time_windows']):
        if location_idx == data['depot']:
            continue
        index = manager.NodeToIndex(location_idx)
        time_dimension.CumulVar(index).SetRange(window[0], window[1])

    # 4. Cấu hình thuật toán tìm lời giải
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    solution = routing.SolveWithParameters(search_parameters)

    if not solution:
        print("Không tìm thấy phương án thỏa mãn các ràng buộc!")
        return

    # 5. In kết quả chi tiết ra màn hình
    routes = []
    arrival_info = {}
    total_distance = 0

    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        route_nodes = []
        route_dist = 0
        route_load = 0

        print(f"\n--- LỘ TRÌNH ĐOÀN TÀU {vehicle_id + 1} ---")
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route_nodes.append(node)
            t_start = format_time(solution.Min(time_dimension.CumulVar(index)))
            route_load += data['demands'][node]

            if node == data['depot']:
                print(f"• Xuất phát: Ga {data['stations'][node]} lúc {t_start}")
            else:
                arrival_info[node] = f"Đến: {t_start}\nGiao: {data['demands'][node]} tấn"
                print(f"• Ga {data['stations'][node]}: Bắt đầu phục vụ lúc {t_start} | Giao {data['demands'][node]} tấn (Tải: {route_load}/600 tấn)")

            prev_index = index
            index = solution.Value(routing.NextVar(index))
            route_dist += routing.GetArcCostForVehicle(prev_index, index, vehicle_id)

        end_node = manager.IndexToNode(index)
        route_nodes.append(end_node)
        t_end = format_time(solution.Min(time_dimension.CumulVar(index)))
        print(f"• Kết thúc: Về lại Ga {data['stations'][end_node]} lúc {t_end}")
        print(f"=> Quãng đường đoàn tàu {vehicle_id + 1}: {route_dist} km")

        routes.append((route_nodes, route_dist, route_load))
        total_distance += route_dist

    # Tính chi phí: 35 lít / 100 km * 20.000 đồng/lít = 7.000 đồng/km[cite: 1]
    total_fuel = total_distance * (35 / 100)
    total_cost = total_fuel * 20000

    print("\n" + "=" * 50)
    print(f"TỔNG QUÃNG ĐƯỜNG CẢ 2 TÀU : {total_distance} km")
    print(f"TỔNG NHIÊN LIỆU TIÊU THỤ  : {total_fuel:.1f} lít")
    print(f"TỔNG CHI PHÍ NHỎ NHẤT     : {total_cost:,.0f} đồng")
    print("=" * 50)

    # Hiển thị biểu đồ
    plot_solution(data, routes, arrival_info, total_distance, total_cost)

if __name__ == '__main__':
    solve_vrptw()
