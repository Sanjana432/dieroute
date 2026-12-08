#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <map>
#include <queue>
#include <utility>
#include <vector>

constexpr int width = 10;
constexpr int height = 8;
constexpr int nodes = width * height;
using Edge = std::pair<int,int>;
using Load = std::map<Edge,int>;

Edge edge(int a, int b) {
    return std::minmax(a, b);
}

std::vector<int> direct(int source, int target) {
    std::vector<int> path{source};
    int at = source;
    while (at % width != target % width) {
        at += at % width < target % width ? 1 : -1;
        path.push_back(at);
    }
    while (at != target) {
        at += at < target ? width : -width;
        path.push_back(at);
    }
    return path;
}

std::vector<int> weighted(int source, int target, const Load& load, int capacity, int penalty) {
    using Item = std::pair<int,int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<Item>> todo;
    std::array<int,nodes> distance, previous;
    distance.fill(std::numeric_limits<int>::max());
    previous.fill(-1);
    distance[source] = 0;
    todo.emplace(0, source);
    while (!todo.empty()) {
        auto [cost, at] = todo.top();
        todo.pop();
        if (cost != distance[at]) continue;
        if (at == target) break;
        const int x = at % width;
        for (const int next : {x ? at-1 : -1, x+1 < width ? at+1 : -1, at-width, at+width}) {
            if (next < 0 || next >= nodes) continue;
            const auto used = load.find(edge(at, next));
            const int congestion = used == load.end() ? 0 : used->second;
            const int candidate = cost + 1 + penalty * std::max(0, congestion + 1 - capacity);
            if (candidate >= distance[next]) continue;
            distance[next] = candidate;
            previous[next] = at;
            todo.emplace(candidate, next);
        }
    }
    std::vector<int> path;
    for (int at = target; at != -1; at = previous[at]) path.push_back(at);
    std::reverse(path.begin(), path.end());
    return path;
}

int main() {
    int capacity, penalty, count;
    if (!(std::cin >> capacity >> penalty >> count) || capacity < 1 || capacity > 4 ||
        penalty < 0 || penalty > 25 || count < 1 || count > 24) return 1;
    Load load;
    for (int index = 0; index < count; ++index) {
        int source, target;
        if (!(std::cin >> source >> target) || source < 0 || source >= nodes ||
            target < 0 || target >= nodes || source == target) return 1;
        const auto path = penalty ? weighted(source, target, load, capacity, penalty) : direct(source, target);
        for (std::size_t i = 1; i < path.size(); ++i)
            ++load[edge(path[i-1], path[i])];
        std::cout << path.size();
        for (const int node : path) std::cout << ' ' << node;
        std::cout << '\n';
    }
}
