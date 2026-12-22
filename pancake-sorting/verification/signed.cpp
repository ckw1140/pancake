// Replay signed pieces without using either matching-based implementation.
// Input: cases.tsv on stdin. Output: counts followed by the exception TSV.
// Positive symbols are cuts seen from their physical left. Zeros are
// separators between independent pieces. Dummy cuts before and after
// each list track changes to the neighboring stretches.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {
using namespace std;

using W = vector<int>;
using Pieces = vector<W>;
using Plan = Pieces;
// 1..26 name the input cuts. Z,H expand a companion. Each of up to
// eight lists also gets a unique pair of unvisited boundary cuts.
constexpr int Z = 27, H = 28, BEFORE = 32, AFTER = 48;

void demand(bool ok, const char *msg) {
    if (!ok)
        throw runtime_error(msg);
}
int letter(char c) {
    demand(c >= 'a' && c <= 'z', "letter outside alphabet");
    return c - 'a' + 1;
}
int slot(int a) { return 64 + a; }
W turned(W v) {
    reverse(v.begin(), v.end());
    for (auto &x : v)
        x = -x;
    return v;
}
void append(W &a, const W &b) { a.insert(a.end(), b.begin(), b.end()); }
void display_append(W &a, const W &b, int sign) {
    if (sign > 0)
        append(a, b);
    else
        for (auto it = b.rbegin(); it != b.rend(); ++it)
            a.push_back(-*it);
}
Pieces words(string field) {
    Pieces out;
    istringstream in(field);
    for (string s; in >> s;) {
        W v;
        for (char c : s)
            v.push_back(letter(c));
        out.push_back(std::move(v));
    }
    return out;
}
string family_name(const Pieces &family) {
    vector<string> names;
    for (const auto &list : family) {
        string s;
        for (int x : list)
            s.push_back('a' + x - 1);
        names.push_back(s);
    }
    sort(names.begin(), names.end());
    string name;
    for (auto &word : names)
        name += (name.empty() ? "" : "|") + word;
    return name;
}

struct Model {
    Pieces units, paths;
    int d = 0, e = 0;
    explicit Model(Pieces u, Pieces p) : units(std::move(u)), paths(std::move(p)) {
        demand(!units.empty() && units.size() <= 8 && !paths.empty(), "invalid template");
        for (auto &path : paths) {
            demand(path.size() >= 2, "short target");
            if (path.size() == 2) {
                demand(!d, "more than one companion");
                d = path[0];
                e = path[1];
            }
        }
    }
    Model expand() const {
        demand(d && e, "no companion");
        auto u = units, p = paths;
        int n = 0;
        for (auto &word : u) {
            if (word[0] == d) {
                word.insert(word.begin(), Z);
                ++n;
            } else if (word[0] == e) {
                word.insert(word.begin(), H);
                ++n;
            }
        }
        demand(n == 2, "companion does not start both units");
        for (auto &path : p)
            if (path.size() == 2)
                path = W{Z, e, d, H};
        return Model(u, p);
    }
    Plan expand(const Plan &plan) const {
        Plan out;
        int found = 0;
        for (const auto &row : plan) {
            W v;
            for (size_t j = 0; j < row.size(); ++j) {
                int x = row[j];
                v.push_back(x);
                if (j + 1 < row.size() && x == d && row[j + 1] == -e) {
                    v.push_back(-H);
                    v.push_back(Z);
                    ++found;
                }
                if (j + 1 < row.size() && x == e && row[j + 1] == -d) {
                    v.push_back(-Z);
                    v.push_back(H);
                    ++found;
                }
            }
            out.push_back(std::move(v));
        }
        demand(found == 1, "companion traversal absent or repeated");
        return out;
    }

    // Glue oriented visit chains directly for every required contact,
    // without walking an alternating matching.
    vector<Plan> plans() const {
        array<int, 64> left{};
        Pieces cuts;
        for (const auto &word : units) {
            int prev = 0;
            for (int x : word) {
                left[x] = -prev;
                prev = x;
                cuts.push_back(W{x});
            }
        }
        int choices = 0;
        for (const auto &p : paths)
            choices += int(p.size()) - 2;
        demand(choices <= 10 && paths.size() <= 4, "oversized template");
        set<Plan> result;
        for (int bits = 0; bits < (1 << choices); ++bits) {
            auto rows = cuts;
            int k = 0;
            bool good = true;
            for (const auto &p : paths) {
                int first = p[0];
                for (size_t i = 1; i < p.size(); ++i) {
                    int x = p[i], second = x, next = 0;
                    if (i + 1 < p.size()) {
                        next = left[x];
                        demand(next < 0, "interior missing predecessor");
                        if ((bits >> k++) & 1)
                            swap(second, next);
                    }
                    int a = -1, b = -1;
                    for (int j = 0; j < int(rows.size()); ++j) {
                        auto &r = rows[j];
                        if (r.back() == first || -r.front() == first)
                            a = j;
                        if (r.back() == second || -r.front() == second)
                            b = j;
                    }
                    demand(a >= 0 && b >= 0, "lost endpoint");
                    if (a == b) {
                        good = false;
                        break;
                    }
                    if (rows[a].back() != first)
                        rows[a] = turned(rows[a]);
                    if (-rows[b].front() != second)
                        rows[b] = turned(rows[b]);
                    append(rows[a], rows[b]);
                    rows.erase(rows.begin() + b);
                    first = next;
                }
                if (!good)
                    break;
            }
            if (!good)
                continue;
            demand(rows.size() == paths.size(), "wrong row count");
            sort(rows.begin(), rows.end());
            do {
                for (int rev = 0; rev < (1 << rows.size()); ++rev) {
                    Plan q = rows;
                    for (int j = 0; j < int(q.size()); ++j)
                        if ((rev >> j) & 1)
                            q[j] = turned(q[j]);
                    demand(result.insert(q).second, "duplicate plan");
                }
            } while (next_permutation(rows.begin(), rows.end()));
        }
        return vector<Plan>(result.begin(), result.end());
    }
    // Check each cut is visited once and every physical pair is correct.
    void validate(const Plan &plan) const {
        array<int, 128> phys{};
        set<int> unused;
        for (const auto &u : units)
            for (int i = 0; i < int(u.size()); ++i) {
                demand(unused.insert(u[i]).second, "duplicate cut");
                phys[slot(u[i])] = u[i];
                if (i + 1 < int(u.size()))
                    phys[slot(-u[i])] = u[i + 1];
            }
        multiset<pair<int, int>> targets;
        for (const auto &p : paths)
            for (int i = 1; i < int(p.size()); ++i)
                targets.insert(minmax(p[i - 1], p[i]));
        for (const auto &row : plan) {
            int last = 0;
            for (int x : row) {
                demand(unused.erase(abs(x)) == 1, "invalid visit");
                if (last) {
                    auto edge = minmax(phys[slot(last)], phys[slot(-x)]);
                    auto it = targets.find(edge);
                    demand(it != targets.end(), "wrong contact");
                    targets.erase(it);
                }
                last = x;
            }
        }
        demand(unused.empty() && targets.empty(), "unfinished plan");
    }
};

// Cache signed displays for the requested subsequences in used pieces.
unordered_map<uint64_t, W> cache;
bool permits(W w, int visit_count) {
    for (int v = 1; v <= visit_count; ++v) {
        auto it = find(w.begin(), w.end(), v);
        if (it == w.end())
            return false;
        reverse(w.begin(), it);
        for (auto p = w.begin(); p != it; ++p)
            *p = -*p;
        w.erase(it);
    }
    return w.empty();
}
W find_witness(const Pieces &fragments, int visit_count) {
    int n = int(fragments.size());
    W order(n);
    iota(order.begin(), order.end(), 1);
    do {
        for (int bits = 0; bits < (1 << n); ++bits) {
            W display;
            for (int i = 0; i < n; ++i)
                display_append(display, fragments[order[i] - 1], ((bits >> i) & 1) ? -1 : 1);
            if (permits(display, visit_count)) {
                for (int i = 0; i < n; ++i)
                    if ((bits >> i) & 1)
                        order[i] = -order[i];
                return order;
            }
        }
    } while (next_permutation(order.begin(), order.end()));
    return {};
}
W choose_display(const Pieces &state, const W &row) {
    array<int, 128> index{};
    demand(row.size() <= 8, "row exceeds cache capacity");
    for (int i = 0; i < int(row.size()); ++i) {
        index[slot(row[i])] = i + 1;
        index[slot(-row[i])] = -i - 1;
    }
    vector<pair<W, int>> selected;
    int found = 0;
    for (int j = 0; j < int(state.size()); ++j) {
        W part;
        for (int x : state[j])
            if (int v = index[slot(x)])
                part.push_back(v);
        if (part.empty())
            continue;
        found += part.size();
        auto other = turned(part);
        if (other < part)
            selected.emplace_back(std::move(other), -j - 1);
        else
            selected.emplace_back(std::move(part), j + 1);
    }
    demand(found == int(row.size()), "missing pending visit");
    sort(selected.begin(), selected.end());
    // At most eight visits. Use six bits per visit: the low five
    // encode a relative visit in [-8,8] and one bit ends each fragment.
    // A leading 1 distinguishes different word lengths.
    uint64_t key = 1;
    for (auto &p : selected) {
        for (int x : p.first)
            key = (key << 6) | uint64_t(16 + x);
        key |= 32; // last cut of this fragment
    }
    auto it = cache.find(key);
    if (it == cache.end()) {
        Pieces fragments;
        for (auto &p : selected)
            fragments.push_back(p.first);
        auto v = find_witness(fragments, int(row.size()));
        it = cache.emplace(key, std::move(v)).first;
    }
    W result;
    for (int x : it->second)
        result.push_back((x < 0 ? -1 : 1) * selected[abs(x) - 1].second);
    return result;
}

// Execute each row on the full signed pieces. The first visit leaves an
// independent boundary where an unspecified extra join would be. Each later
// visit joins the prefix to the suffix. All boundaries and spectator cuts
// ahead of a visited cut are reversed in the simulation.
void play(Pieces &state, const W &row, const W &order) {
    W display;
    vector<bool> used(state.size());
    for (int id : order) {
        int j = abs(id) - 1;
        demand(!used[j], "a piece used twice");
        used[j] = true;
        if (!display.empty())
            display.push_back(0);
        display_append(display, state[j], id);
    }
    bool first = true;
    for (int x : row) {
        auto it = find(display.begin(), display.end(), x);
        demand(it != display.end(), "requested output on wrong side");
        reverse(display.begin(), it);
        for (auto p = display.begin(); p != it; ++p)
            *p = -*p;
        if (first) {
            *it = 0;
            first = false;
        } else
            display.erase(it);
    }
    Pieces after;
    W piece;
    for (int x : display) {
        if (x)
            piece.push_back(x);
        else if (!piece.empty()) {
            after.push_back(std::move(piece));
            piece.clear();
        }
    }
    if (!piece.empty())
        after.push_back(std::move(piece));
    for (int j = 0; j < int(state.size()); ++j)
        if (!used[j])
            after.push_back(std::move(state[j]));
    state = std::move(after);
}

struct Scene {
    Pieces state, expanded, expected, expanded_expected;
};
Pieces canon(Pieces pieces) {
    for (auto &band : pieces) {
        auto rev = turned(band);
        if (rev < band)
            band = std::move(rev);
    }
    sort(pieces.begin(), pieces.end());
    return pieces;
}
Pieces initial(const Pieces &family, const W &match) {
    Pieces pieces;
    for (int i = 0; i < int(family.size()); ++i) {
        if (match[i] >= 0 && match[i] < i)
            continue;
        W band{BEFORE + i};
        append(band, family[i]);
        band.push_back(AFTER + i);
        int j = match[i];
        if (j >= 0) {
            band.push_back(-AFTER - j);
            display_append(band, family[j], -1);
            band.push_back(-BEFORE - j);
        }
        pieces.push_back(std::move(band));
    }
    return pieces;
}
Pieces target(const Pieces &family, const W &match, const Model &model) {
    Pieces expected;
    map<int, int> starts;
    for (int i = 0; i < int(family.size()); ++i) {
        starts[family[i][0]] = BEFORE + i;
        if (match[i] < 0)
            expected.push_back(W{AFTER + i});
        else if (match[i] > i)
            expected.push_back(W{AFTER + i, -AFTER - match[i]});
    }
    for (const auto &p : model.paths) {
        int x = p.front(), y = p.back();
        if (starts.count(x) && starts.count(y)) {
            expected.push_back(W{starts[x], -starts[y]});
            starts.erase(x);
            starts.erase(y);
        }
    }
    for (auto kv : starts)
        expected.push_back(W{kv.second});
    return canon(expected);
}
Pieces expand_lists(const Pieces &lists, const Model &model) {
    Pieces full;
    for (auto &list : lists) {
        W word;
        for (int x : list) {
            if (x == model.d)
                word.push_back(Z);
            if (x == model.e)
                word.push_back(H);
            word.push_back(x);
        }
        full.push_back(std::move(word));
    }
    return full;
}

// In a successful plan, require the expanded plan to work with exactly
// the same signed piece order at each row, without a new search.
bool verify(const Plan &plan, const Scene &scene, const Plan &extended = {}) {
    auto state = scene.state;
    Pieces thick;
    if (!extended.empty())
        thick = scene.expanded;
    for (int j = 0; j < int(plan.size()); ++j) {
        auto witness = choose_display(state, plan[j]);
        if (witness.empty())
            return false;
        play(state, plan[j], witness);
        if (!extended.empty()) {
            play(thick, extended[j], witness);
            demand(thick.size() == state.size(), "expanded band count mismatch");
            for (int i = 0; i < int(state.size()); ++i) {
                W projected;
                for (int x : thick[i])
                    if (abs(x) != Z && abs(x) != H)
                        projected.push_back(x);
                demand(projected == state[i], "expanded boundary mismatch");
            }
        }
    }
    demand(canon(state) == scene.expected, "stretch invariant failure");
    if (!extended.empty()) {
        demand(canon(thick) == scene.expanded_expected, "expanded stretch invariant failure");
    }
    return true;
}

vector<W> all_matches(int n) {
    vector<W> matches;
    W m(n, -2);
    function<void(int)> rec = [&](int i) {
        while (i < n && m[i] != -2)
            ++i;
        if (i == n) {
            matches.push_back(m);
            return;
        }
        for (int j = i + 1; j < n; ++j)
            if (m[j] == -2) {
                m[i] = j;
                m[j] = i;
                rec(i + 1);
                m[j] = -2;
            }
        m[i] = -1;
        rec(i + 1);
        m[i] = -2;
    };
    rec(0);
    return matches;
}

struct Count {
    int plans = 0, families = 0, states = 0, fail = 0, verified = 0, expanded = 0;
    int maxlen = 0, maxlen2 = 0, rejected_states = 0;
    int empty_fail = 0, linked_fail = 0, adaptive_only = 0;
    void add(const Count &t) {
        plans += t.plans;
        families += t.families;
        states += t.states;
        fail += t.fail;
        verified += t.verified;
        expanded += t.expanded;
        rejected_states += t.rejected_states;
        empty_fail += t.empty_fail;
        linked_fail += t.linked_fail;
        adaptive_only += t.adaptive_only;
        maxlen = max(maxlen, t.maxlen);
        maxlen2 = max(maxlen2, t.maxlen2);
    }
    void print(string name) const {
        cout << name << '\t' << plans << '\t' << families << '\t' << states << '\t' << fail << '\t'
             << verified << '\t' << expanded << '\t' << rejected_states << '\t' << maxlen << '\t'
             << maxlen2 << '\t' << empty_fail << '\t' << linked_fail << '\t' << adaptive_only
             << endl;
    }
};

Count audit(const string &name, const Model &model, ostream &exceptions) {
    auto plans = model.plans();
    demand(!plans.empty(), "no candidate plans");
    vector<Plan> extended(plans.size());
    auto large = model.d ? model.expand() : model;
    Count count;
    for (int i = 0; i < int(plans.size()); ++i) {
        model.validate(plans[i]);
        for (auto &row : plans[i])
            count.maxlen = max(count.maxlen, int(row.size()));
        if (model.d) {
            extended[i] = model.expand(plans[i]);
            large.validate(extended[i]);
            for (auto &row : extended[i])
                count.maxlen2 = max(count.maxlen2, int(row.size()));
        }
    }
    count.plans = int(plans.size());
    int n = int(model.units.size());
    vector<vector<W>> matchings(n + 1);
    for (int m = 1; m <= n; ++m)
        matchings[m] = all_matches(m);
    // Locate the empty matching explicitly for each list count.
    vector<size_t> empty(n + 1);
    for (int m = 1; m <= n; ++m) {
        const auto &all = matchings[m];
        auto it = find(all.begin(), all.end(), W(m, -1));
        demand(it != all.end(), "missing empty matching");
        empty[m] = size_t(it - all.begin());
    }
    set<string> failures, adaptive;
    auto check_family = [&](const Pieces &family) {
        ++count.families;
        vector<Scene> scenes;
        auto expanded = model.d ? expand_lists(family, model) : Pieces{};
        for (const W &matching : matchings[family.size()]) {
            Scene scene;
            scene.state = initial(family, matching);
            scene.expected = target(family, matching, model);
            if (model.d) {
                scene.expanded = initial(expanded, matching);
                scene.expanded_expected = target(expanded, matching, large);
                demand(scene.expanded_expected == scene.expected, "expanded expected differs");
            }
            scenes.push_back(std::move(scene));
            ++count.states;
        }
        // One plan is fixed across the entire family. Only its witnessing
        // presentations may be chosen separately for each matching and row.
        for (int pi = 0; pi < int(plans.size()); ++pi) {
            bool success = true;
            for (const auto &scene : scenes)
                if (!verify(plans[pi], scene)) {
                    success = false;
                    break;
                }
            if (!success)
                continue;
            for (const auto &scene : scenes) {
                demand(verify(plans[pi], scene, extended[pi]), "replay failure");
                ++count.verified;
                if (model.d)
                    ++count.expanded;
            }
            return;
        }
        // Deliberately reverse the two quantifiers on every failure.
        // Record families where each matching works separately, yet
        // no fixed plan succeeds for all of them.
        vector<bool> feasible(scenes.size());
        size_t best = 0;
        for (const auto &plan : plans) {
            size_t covered = 0;
            for (size_t i = 0; i < scenes.size(); ++i) {
                if (verify(plan, scenes[i])) {
                    feasible[i] = true;
                    ++covered;
                }
            }
            best = max(best, covered);
        }
        demand(best < scenes.size(), "rejected a universal plan");
        if (find(feasible.begin(), feasible.end(), false) == feasible.end()) {
            demand(scenes.size() == 4 && best == 3, "unexpected matching coverage");
            adaptive.insert(family_name(family));
            ++count.adaptive_only;
        } else if (!feasible[empty[family.size()]]) {
            ++count.empty_fail;
        } else {
            ++count.linked_fail;
        }
        ++count.fail;
        count.rejected_states += scenes.size();
        demand(failures.insert(family_name(family)).second, "duplicate failed family");
    };

    // Restricted growth strings enumerate ordinary set partitions. Then
    // independently permute the unit indices in each block.
    W code(n);
    function<void(int, int)> partition = [&](int i, int m) {
        if (i == n) {
            Pieces blocks(m), family(m);
            for (int j = 0; j < n; ++j)
                blocks[code[j]].push_back(j);
            function<void(int)> order = [&](int b) {
                if (b == m) {
                    check_family(family);
                    return;
                }
                do {
                    family[b].clear();
                    for (int index : blocks[b])
                        append(family[b], model.units[index]);
                    order(b + 1);
                } while (next_permutation(blocks[b].begin(), blocks[b].end()));
            };
            order(0);
            return;
        }
        for (int v = 0; v <= m; ++v) {
            code[i] = v;
            partition(i + 1, max(m, v + 1));
        }
    };
    partition(0, 0);
    if (name == "B3")
        demand(adaptive == set<string>{"c|ua|vrwb", "uac|vr|wb"}, "wrong B3 quantifier examples");
    else
        demand(adaptive.empty(), "unexpected quantifier example");
    demand(count.fail == count.empty_fail + count.linked_fail + count.adaptive_only,
           "failure accounting");
    demand(count.verified + count.rejected_states == count.states, "state accounting");
    for (auto &f : failures)
        exceptions << name << '\t' << f << '\n';
    count.print(name);
    return count;
}

} // namespace

int main() {
    try {
        string line;
        getline(cin, line);
        demand(line == "case\tunits\tpaths\tfailures", "unexpected template header");
        ostringstream exceptions;
        exceptions << "case\tfamily\n";
        cout << "case\tplans\tfamilies\tstates\tfailures\tconfirmed_states\tquartet_replays\t"
                "states_in_failed_families\tmax_row\tmax_expanded_row\t"
                "empty_fail\tlinked_fail\tadaptive_only\n";
        Count total;
        while (getline(cin, line)) {
            string name, units, paths;
            istringstream stream(line);
            getline(stream, name, '\t');
            getline(stream, units, '\t');
            getline(stream, paths, '\t');
            demand(!name.empty() && !units.empty() && !paths.empty(), "incomplete template");
            total.add(audit(name, Model(words(units), words(paths)), exceptions));
        }
        total.print("total");
        cout << exceptions.str();
    } catch (const exception &e) {
        cerr << "signed replay: " << e.what() << '\n';
        return 1;
    }
}
