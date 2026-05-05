import streamlit as st
import random
import time
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List, Optional

# -------------------------- 核心数据结构 --------------------------
@dataclass
class ParkingSpace:
    """停车位实体类"""
    space_id: str          # 车位编号
    is_occupied: bool = False  # 是否占用
    owner: Optional[str] = None  # 预定/占用车主
    reserve_time: Optional[datetime] = None  # 预定时间

class ParkingCenter:
    """停车场控制中心（核心管理系统）"""
    def __init__(self, total_spaces: int = 20):
        self.total_spaces = total_spaces
        self.spaces: Dict[str, ParkingSpace] = {}
        self.init_parking_lot()

    def init_parking_lot(self):
        """初始化所有车位"""
        for i in range(1, self.total_spaces + 1):
            space_id = f"A{i:02d}" if i <= 10 else f"B{i-10:02d}"
            self.spaces[space_id] = ParkingSpace(space_id=space_id)

    def get_free_spaces(self) -> List[str]:
        """获取所有空闲车位编号"""
        return [sid for sid, space in self.spaces.items() if not space.is_occupied]

    def get_occupied_spaces(self) -> List[str]:
        """获取所有占用车位编号"""
        return [sid for sid, space in self.spaces.items() if space.is_occupied]

    def count_free_spaces(self) -> int:
        """统计空闲车位数"""
        return len(self.get_free_spaces())

    def simulate_occupancy(self):
        """【模拟】随机占用/释放车位（模拟真实停车场状态）"""
        for space in self.spaces.values():
            # 已占用：30%概率释放
            if space.is_occupied:
                if random.random() < 0.3:
                    space.is_occupied = False
                    space.owner = None
                    space.reserve_time = None
            # 空闲：40%概率被占用
            else:
                if random.random() < 0.4:
                    space.is_occupied = True
                    space.owner = "系统模拟车辆"

    def reserve_space(self, space_id: str, user_name: str) -> bool:
        """车位预定功能（模拟手机APP预定）"""
        if space_id not in self.spaces:
            return False
        space = self.spaces[space_id]
        if not space.is_occupied:
            space.is_occupied = True
            space.owner = user_name
            space.reserve_time = datetime.now()
            return True
        return False

    def cancel_reserve(self, space_id: str) -> bool:
        """取消预定"""
        if space_id not in self.spaces:
            return False
        space = self.spaces[space_id]
        if space.is_occupied and space.owner != "系统模拟车辆":
            space.is_occupied = False
            space.owner = None
            space.reserve_time = None
            return True
        return False

# -------------------------- Streamlit 网页界面 --------------------------
def main():
    st.set_page_config(
        page_title="智能停车场管理系统",
        page_icon="🅿️",
        layout="wide"
    )
    st.title("🅿️ 智能停车场管理系统")
    st.markdown("### 控制中心 + 手机APP预定 + 实时车位展示")

    # 初始化会话状态（只执行一次）
    if "parking_center" not in st.session_state:
        st.session_state.parking_center = ParkingCenter(total_spaces=20)
    parking = st.session_state.parking_center

    # 顶部统计栏
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("总车位数量", parking.total_spaces)
    with col2:
        free_count = parking.count_free_spaces()
        st.metric("空闲车位数量", free_count)
    with col3:
        occupied_count = parking.total_spaces - free_count
        st.metric("已占用车位", occupied_count)

    st.divider()

    # 双标签页：管理员控制中心 | 手机APP用户端
    tab1, tab2 = st.tabs(["🎛️ 控制中心（管理员）", "📱 手机APP（用户预定）"])

    # -------------------------- 标签1：管理员控制中心 --------------------------
    with tab1:
        st.subheader("停车场实时状态模拟")
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🔄 模拟车位占用/释放"):
                parking.simulate_occupancy()
                st.success("✅ 停车场状态已更新！")
        with col_btn2:
            if st.button("🔁 重置所有车位"):
                st.session_state.parking_center = ParkingCenter(20)
                st.success("✅ 车位已全部重置为空闲！")

        st.subheader("车位实时分布图")
        # 车位可视化展示
        space_cols = st.columns(5)
        for idx, (space_id, space) in enumerate(parking.spaces.items()):
            col = space_cols[idx % 5]
            with col:
                if space.is_occupied:
                    st.error(f"🚗 {space_id}\n\n{space.owner if space.owner else '已占用'}")
                else:
                    st.success(f"✅ {space_id}\n\n空闲可用")

    # -------------------------- 标签2：手机APP（用户预定） --------------------------
    with tab2:
        st.subheader("📱 手机APP - 车位查询与预定")
        free_spaces = parking.get_free_spaces()

        if not free_spaces:
            st.warning("⚠️ 当前无空闲车位，无法预定！")
        else:
            st.info(f"✅ 当前空闲车位：{', '.join(free_spaces)}")
            
            # 预定表单
            with st.form("reserve_form"):
                user_name = st.text_input("请输入你的姓名（模拟车主）")
                selected_space = st.selectbox("选择要预定的车位", free_spaces)
                submit = st.form_submit_button("📲 确认预定车位")

                if submit:
                    if not user_name:
                        st.error("请输入姓名！")
                    else:
                        success = parking.reserve_space(selected_space, user_name)
                        if success:
                            st.success(f"✅ 预定成功！车位 {selected_space} 已为 {user_name} 预留")
                            st.balloons()
                        else:
                            st.error("❌ 预定失败，车位已被占用！")

        # 取消预定功能
        st.divider()
        st.subheader("❌ 取消车位预定")
        user_reserved = [sid for sid, s in parking.spaces.items() if s.is_occupied and s.owner != "系统模拟车辆"]
        
        if user_reserved:
            cancel_space = st.selectbox("选择要取消的预定车位", user_reserved)
            if st.button("确认取消预定"):
                if parking.cancel_reserve(cancel_space):
                    st.success(f"✅ 车位 {cancel_space} 已取消预定！")
                else:
                    st.error("❌ 取消失败！")
        else:
            st.info("暂无用户预定记录")

    # 自动刷新（可选）
    st.markdown("---")
    st.caption(f"系统最后更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()