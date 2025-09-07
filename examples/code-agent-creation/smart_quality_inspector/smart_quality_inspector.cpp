/*
算法思路总结：
使用二分查找确定最优参数W，使得检验结果y与标准值s的差值|s-y|最小。
对于每个候选W值，使用前缀和数组快速计算所有区间的检验值之和。
时间复杂度：O((n+m)log(max_w))
空间复杂度：O(n+m)
*/

#include <iostream>
#include <vector>
#include <algorithm>
#include <climits>
#include <cmath>
using namespace std;

typedef long long ll;

void fast_io() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cout.tie(nullptr);
}

ll calc(int W, const vector<pair<int, int>>& ores, const vector<pair<int, int>>& intervals) {
    int n = ores.size();
    vector<ll> pre_cnt(n + 1, 0);
    vector<ll> pre_sum(n + 1, 0);
    
    // 构建前缀和数组
    for (int i = 1; i <= n; i++) {
        int w = ores[i-1].first;
        int v = ores[i-1].second;
        
        pre_cnt[i] = pre_cnt[i-1];
        pre_sum[i] = pre_sum[i-1];
        
        if (w >= W) {
            pre_cnt[i]++;
            pre_sum[i] += v;
        }
    }
    
    // 计算所有区间的检验值之和
    ll total_y = 0;
    for (const auto& interval : intervals) {
        int l = interval.first;
        int r = interval.second;
        
        ll cnt = pre_cnt[r] - pre_cnt[l-1];
        ll sum_val = pre_sum[r] - pre_sum[l-1];
        total_y += cnt * sum_val;
    }
    
    return total_y;
}

int main() {
    fast_io();
    
    int n, m;
    ll s;
    cin >> n >> m >> s;
    
    vector<pair<int, int>> ores(n);
    int min_w = INT_MAX, max_w = 0;
    
    for (int i = 0; i < n; i++) {
        cin >> ores[i].first >> ores[i].second;
        min_w = min(min_w, ores[i].first);
        max_w = max(max_w, ores[i].first);
    }
    
    vector<pair<int, int>> intervals(m);
    for (int i = 0; i < m; i++) {
        cin >> intervals[i].first >> intervals[i].second;
    }
    
    // 二分查找W
    int left = min_w - 1;      // 最小可能值
    int right = max_w + 2;     // 最大可能值+1（确保包含所有情况）
    ll min_diff = 1e18;        // 初始化最小差值为一个很大的数
    
    while (left <= right) {
        int mid = left + (right - left) / 2;
        ll y = calc(mid, ores, intervals);
        
        // 更新最小差值
        ll diff = llabs(s - y);
        if (diff < min_diff) {
            min_diff = diff;
        }
        
        // 根据y与s的关系调整二分边界
        if (y > s) {
            // y太大，需要增大W来减小y
            left = mid + 1;
        } else {
            // y太小或等于s，需要减小W来增大y
            right = mid - 1;
        }
    }
    
    cout << min_diff << endl;
    
    return 0;
}