// Forward simulation for the fixed templates supplied by check.py.
// Input is one line of indivisible units followed by one plan per line.
// Lowercase outputs the left slot. Uppercase outputs the right slot.
#include <algorithm>
#include <array>
#include <cassert>
#include <cctype>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
using namespace std;
using State = array<int, 53>;
using Row = vector<int>;
using Plan = vector<Row>;
constexpr int free_end = 52;
vector<Plan> plans;
unordered_map<uint64_t, bool> cache;
int families = 0, projections = 0, failures = 0;

int slot(char c) {
    assert(isalpha(c));
    return 2 * (tolower(c) - 'a') + (isupper(c) != 0);
}

string turn(string word) {
    reverse(word.begin(), word.end());
    for (char& c : word) c ^= 1;
    return word;
}

void connect(State& state, int x, int y) {
    if (x != free_end) state[x] = y;
    if (y != free_end) state[y] = x;
}

// Canonicalize the projected matching. In visit order, output slots have
// indices 0,2,...,2k-2. Bypassing a pending cut crosses to its other slot.
bool possible(const State& state, const Row& row) {
    int k = static_cast<int>(row.size());
    assert(k > 0 && k <= 6);
    array<int, 52> index;
    index.fill(-1);
    for (int i = 0; i < k; ++i) {
        index[row[i]] = 2 * i;
        index[row[i] ^ 1] = 2 * i + 1;
    }
    array<int, 12> link{};
    uint64_t key = 0;  // 12 slots x 5 bits, plus 4 bits for row length.
    for (int i = 0; i < 2 * k; ++i) {
        int x = state[row[i / 2] ^ (i & 1)];
        int steps = 0;
        while (x != free_end && index[x] < 0) {
            x = state[x ^ 1];
            assert(++steps <= 26);
        }
        link[i] = (x == free_end) ? -1 : index[x];
        key = (key << 5) | (link[i] + 1);
    }
    key = (key << 4) | k;
    auto found = cache.find(key);
    if (found != cache.end()) return found->second;

    // A piece is a signed word of cuts, encoded by the slot on the left.
    // Walk from a free end to recover each piece once.
    vector<string> pieces;
    unsigned seen = 0;
    for (int i = 0; i < 2 * k; ++i) {
        if (link[i] >= 0 || (seen & (1u << (i / 2)))) continue;
        string word;
        for (int j = i; j >= 0; j = link[j ^ 1]) {
            assert(!(seen & (1u << (j / 2))));
            seen |= 1u << (j / 2);
            word.push_back(static_cast<char>(j));
        }
        pieces.push_back(word);
    }
    if (seen != (1u << k) - 1) return cache[key] = false;

    sort(pieces.begin(), pieces.end());
    do {
        for (unsigned sign = 0; sign < (1u << pieces.size()); ++sign) {
            string word;
            for (size_t i = 0; i < pieces.size(); ++i)
                word += ((sign >> i) & 1) ? turn(pieces[i]) : pieces[i];
            bool ok = true;
            for (int i = 0; i < k; ++i) {
                auto pos = word.find(static_cast<char>(2 * i));
                if (pos == string::npos) {
                    ok = false;
                    break;
                }
                word = turn(word.substr(0, pos)) + word.substr(pos + 1);
            }
            if (ok) return cache[key] = true;
        }
    } while (next_permutation(pieces.begin(), pieces.end()));
    return cache[key] = false;
}

bool works(State state, const Plan& plan) {
    for (const Row& row : plan) {
        if (!possible(state, row)) return false;
        // Splice each output to the following input. A closed loop is invalid.
        for (size_t i = 1; i < row.size(); ++i) {
            int x = row[i - 1], y = row[i] ^ 1;
            if (state[x] == y) return false;
            connect(state, state[x], state[y]);
            state[x] = state[y] = free_end;
        }
        for (int x : {row.front() ^ 1, row.back()}) {
            state[state[x]] = free_end;
            state[x] = free_end;
        }
    }
    return true;
}

// Generate maximal matchings. When there is an odd number of free tails,
// either the last one stays free or it is paired with another tail.
void match(State& state, vector<int>& tails, int n, vector<State>& out) {
    if (n <= 1) {
        out.push_back(state);
        return;
    }
    if (n % 2) match(state, tails, n - 1, out);
    int x = tails[n - 1];
    for (int i = 0; i < n - 1; ++i) {
        swap(tails[i], tails[n - 2]);
        int y = tails[n - 2];
        connect(state, x, y);
        match(state, tails, n - 2, out);
        state[x] = state[y] = free_end;
        swap(tails[i], tails[n - 2]);
    }
}

void assess(const vector<string>& lists) {
    State state;
    state.fill(free_end);
    vector<int> tails;
    for (const string& word : lists) {
        for (size_t i = 1; i < word.size(); ++i)
            connect(state, slot(word[i - 1]) ^ 1, slot(word[i]));
        tails.push_back(slot(word.back()) ^ 1);
    }
    vector<State> states;
    match(state, tails, static_cast<int>(tails.size()), states);
    ++families;
    projections += static_cast<int>(states.size());
    for (const Plan& plan : plans) {
        if (all_of(states.begin(), states.end(),
                   [&](const State& s) { return works(s, plan); })) return;
    }
    ++failures;
    for (size_t i = 0; i < lists.size(); ++i)
        cout << (i ? "|" : "") << lists[i];
    cout << '\n';
}
}  // namespace

int main() {
    using namespace std;
    string line, word;
    if (!getline(cin, line)) return 1;
    istringstream first(line);
    vector<string> units;
    while (first >> word) units.push_back(word);
    if (units.empty() || units.size() > 8) return 2;
    while (getline(cin, line)) {
        istringstream input(line);
        Plan plan;
        while (input >> word) {
            if (word.size() > 6) return 3;
            Row row;
            for (char c : word) row.push_back(slot(c));
            plan.push_back(row);
        }
        if (!plan.empty()) plans.push_back(plan);
    }
    if (plans.empty()) return 4;
    sort(units.begin(), units.end());
    // Each ordered word of units with a split mask gives a list family.
    // Sorting lists by first letter chooses one representative per family.
    do {
        for (unsigned mask = 0; mask < (1u << (units.size() - 1)); ++mask) {
            vector<string> lists{units.front()};
            bool canonical = true;
            for (size_t i = 1; i < units.size(); ++i) {
                if ((mask >> (i - 1)) & 1) {
                    if (lists.back().front() >= units[i].front()) {
                        canonical = false;
                        break;
                    }
                    lists.push_back(units[i]);
                } else {
                    lists.back() += units[i];
                }
            }
            if (canonical) assess(lists);
        }
    } while (next_permutation(units.begin(), units.end()));
    cout << families << ' ' << projections << ' ' << failures << '\n';
}
