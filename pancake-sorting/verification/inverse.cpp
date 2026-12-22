// Independent finite check for the unsigned pancake templates (C++17).
//
// Each input record has three lines: a name, the indivisible P units, and
// the target Q paths. Separate the words on each line with whitespace.
// Output: name plans partitions states failures [exception ...]
//
// This checker generates successful signed words *backward*. It reconstructs
// the projection of each row from the initial matching and all earlier
// contacts. It tests every matching of the right ends, including the empty
// matching. Its conclusions concern only the supplied finite templates.

#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

namespace {

using Words = std::vector<std::string>;
using Slots = std::vector<int>;
using Mask = std::uint64_t;

constexpr int alphabet = 26;
constexpr int slot_count = 2 * alphabet;
constexpr int free_end = -1;
constexpr int max_row = 6;
constexpr int max_letters = 11;
constexpr int max_units = 8;
constexpr int max_paths = 4;

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

Words split(const std::string& line) {
    std::istringstream in(line);
    Words words;
    for (std::string word; in >> word;) words.push_back(word);
    return words;
}

// Cut x has slots L_x and R_x. XOR with 1 takes the opposite slot.
int left(char x)  { return 2 * (x - 'a'); }
int right(char x) { return left(x) ^ 1; }

using Matching = std::array<int, slot_count>;

Matching empty_matching() {
    Matching m;
    m.fill(free_end);
    return m;
}

void join(Matching& m, int a, int b) {
    require(a >= 0 && a < slot_count && b >= 0 && b < slot_count && a != b,
            "invalid endpoints");
    require(m[a] == free_end && m[b] == free_end, "slot used twice");
    m[a] = b;
    m[b] = a;
}

std::string letters(const Words& words) {
    std::string all;
    for (const auto& word : words) all += word;
    for (char c : all) require('a' <= c && c <= 'z', "expected lowercase a-z");
    std::sort(all.begin(), all.end());
    require(std::adjacent_find(all.begin(), all.end()) == all.end(),
            "a cut name occurs more than once");
    return all;
}

// In local row coordinates the output of visit i is 2*i and its input is
// 2*i+1. Four bits per slot store the mate plus one, with zero for no mate.
static_assert(2 * max_row < 16 && 4 * 2 * max_row <= 64);
Mask field(int slot, int mate) {
    return Mask(mate + 1) << (4 * slot);
}

using Allowed = std::array<std::unordered_set<Mask>, max_row + 1>;

// In a signed word each entry names the slot currently on the left of
// that cut. To undo visit i, choose where it was, turn over the preceding
// prefix, and insert i with its output facing left. The k! choices recover
// every successful starting word for the prescribed order and direction.
void undo_visits(Allowed& allowed, int k, int i, const Slots& word) {
    if (i >= 0) {
        for (int pos = 0; pos <= static_cast<int>(word.size()); ++pos) {
            Slots previous = word;
            std::reverse(previous.begin(), previous.begin() + pos);
            for (int j = 0; j < pos; ++j) previous[j] ^= 1;
            previous.insert(previous.begin() + pos, 2 * i);
            undo_visits(allowed, k, i - 1, previous);
        }
        return;
    }

    // Bands may end at any gaps of this word. A matching can realize the
    // word exactly when its links are a subset of the displayed adjacencies.
    std::vector<Mask> masks{0};
    for (int j = 1; j < k; ++j) {
        const int a = word[j - 1] ^ 1, b = word[j];
        const Mask link = field(a, b) | field(b, a);
        const auto count = masks.size();
        for (std::size_t h = 0; h < count; ++h) masks.push_back(masks[h] | link);
    }
    allowed[k].insert(masks.begin(), masks.end());
}

struct Row {
    Slots outputs;        // Physical slots in chronological visit order.
    Matching local;       // Physical slot -> local slot for this row only.
    Matching bypass;      // Earlier contacts and the still unvisited cuts.
};
using Plan = std::vector<Row>;

// From each slot of the row, follow an initial link, then a bypass edge,
// then an initial link, and so on. Stop at a listed slot or a free end.
// No intermediate splicing or choice of an earlier witness is needed.
bool works(const Plan& plan, const Matching& initial, const Allowed& allowed) {
    for (const auto& row : plan) {
        const int k = static_cast<int>(row.outputs.size());
        Mask projection = 0;
        for (int j = 0; j < 2 * k; ++j) {
            int x = initial[row.outputs[j / 2] ^ (j % 2)];
            int steps = 0;
            while (x != free_end && row.local[x] == free_end) {
                require(++steps <= slot_count, "trace failed to terminate");
                const int next = row.bypass[x];
                x = next == free_end ? free_end : initial[next];
            }
            if (x != free_end) projection |= field(j, row.local[x]);
        }
        if (!allowed[k].count(projection)) return false;
    }
    return true;
}

// Cuts and required contacts alternate. Each free contact slot gives a
// choice of first input for the next row. Walking to the other free slot
// fixes the row and its direction. Choosing recursively enumerates all
// orders and both directions of every open component.
void choose_rows(const Matching& contacts, const Matching& current,
                 const Slots& starts, int remaining, Plan& prefix,
                 std::vector<Plan>& plans) {
    if (starts.empty()) {
        // A positive remainder consists of closed alternating cycles.
        if (remaining == 0) plans.push_back(prefix);
        return;
    }

    for (int first : starts) {
        Row row{{}, empty_matching(), current};
        int input = first;
        while (input != free_end) {
            const int i = static_cast<int>(row.outputs.size());
            require(i < max_row, "row exceeds the supported length");
            const int output = input ^ 1;
            require(current[input] == output, "repeated or missing cut");
            row.outputs.push_back(output);
            row.local[output] = 2 * i;
            row.local[input] = 2 * i + 1;
            row.bypass[input] = row.bypass[output] = free_end;
            input = contacts[output];
        }

        Slots next_starts;
        for (int s : starts) {
            if (s != first && s != row.outputs.back()) next_starts.push_back(s);
        }
        require(next_starts.size() + 2 == starts.size(), "inconsistent row ends");

        Matching next = row.bypass;
        for (std::size_t j = 1; j < row.outputs.size(); ++j)
            join(next, row.outputs[j - 1], row.outputs[j] ^ 1);

        const int length = static_cast<int>(row.outputs.size());
        prefix.push_back(std::move(row));
        choose_rows(contacts, next, next_starts, remaining - length, prefix, plans);
        prefix.pop_back();
    }
}

std::vector<Plan> make_plans(const Words& units, const Words& paths) {
    require(!units.empty() && units.size() <= max_units, "unsupported unit count");
    require(!paths.empty() && paths.size() <= max_paths, "unsupported path count");
    const auto names = letters(units);
    require(names.size() <= max_letters && names == letters(paths),
            "incompatible or oversized sets of cuts");

    Matching cuts = empty_matching();
    for (char c : names) join(cuts, left(c), right(c));
    auto predecessor_slot = empty_matching();
    for (const auto& unit : units) {
        for (std::size_t j = 1; j < unit.size(); ++j)
            predecessor_slot[left(unit[j])] = right(unit[j - 1]);
    }

    int interior_count = 0;
    for (const auto& path : paths) {
        require(path.size() >= 2, "expected a nontrivial target path");
        interior_count += static_cast<int>(path.size()) - 2;
    }
    static_assert(max_letters < 31);
    std::vector<Plan> plans;
    for (int bits = 0; bits < (1 << interior_count); ++bits) {
        // Each endpoint uses its L slot. At an interior letter y, assign
        // L_y and R_pred(y) to the two path neighbors in either order.
        int choices = bits;
        Matching contacts = empty_matching();
        for (const auto& path : paths) {
            int last = left(path.front());
            for (std::size_t j = 1; j + 1 < path.size(); ++j) {
                int a = left(path[j]), b = predecessor_slot[a];
                require(b != free_end, "interior has no prescribed P predecessor");
                if (choices & 1) std::swap(a, b);
                choices >>= 1;
                join(contacts, last, a);
                last = b;
            }
            join(contacts, last, left(path.back()));
        }

        Slots starts;
        for (int s = 0; s < slot_count; ++s)
            if (cuts[s] != free_end && contacts[s] == free_end) starts.push_back(s);
        Plan prefix;
        choose_rows(contacts, cuts, starts, static_cast<int>(names.size()),
                    prefix, plans);
    }
    return plans;
}

// For the first remaining tail, leave it free or pair it with any one
// of the others. This generates each partial or perfect matching once.
void match_tails(const Matching& links, const Slots& tails,
                 std::vector<Matching>& states) {
    if (tails.empty()) {
        states.push_back(links);
        return;
    }
    const Slots rest(tails.begin() + 1, tails.end());
    match_tails(links, rest, states);
    for (std::size_t j = 0; j < rest.size(); ++j) {
        auto paired = links;
        join(paired, tails.front(), rest[j]);
        auto fewer = rest;
        fewer.erase(fewer.begin() + j);
        match_tails(paired, fewer, states);
    }
}

struct Audit {
    const Allowed& allowed;
    const std::vector<Plan>& plans;
    std::uint64_t partitions = 0;
    std::uint64_t state_count = 0;
    Words failures;

    void test(Words lists) {
        ++partitions;
        Matching links = empty_matching();
        Slots tails;
        for (const auto& list : lists) {
            for (std::size_t j = 1; j < list.size(); ++j)
                join(links, right(list[j - 1]), left(list[j]));
            tails.push_back(right(list.back()));
        }
        std::vector<Matching> states;
        match_tails(links, tails, states);
        state_count += states.size();

        // One fixed plan must work for all states of this partition.
        // The witnessing starting word may change from row to row.
        for (const auto& plan : plans) {
            if (std::all_of(states.begin(), states.end(), [&](const Matching& s) {
                    return works(plan, s, allowed);
                })) return;
        }

        std::sort(lists.begin(), lists.end());
        std::string key;
        for (const auto& list : lists) {
            if (!key.empty()) key += '|';
            key += list;
        }
        failures.push_back(key);
    }

    // Insert units in a fixed order, either anywhere in an existing list
    // or as a new singleton list. List order is fixed by creation time.
    // Removing the last inserted unit recovers the unique parent.
    void insert_units(const Words& units, std::size_t index,
                      std::vector<Words> groups) {
        if (index == units.size()) {
            Words lists;
            for (const auto& group : groups) {
                std::string list;
                for (const auto& unit : group) list += unit;
                lists.push_back(std::move(list));
            }
            test(std::move(lists));
            return;
        }
        for (auto& group : groups) {
            for (std::size_t j = 0; j <= group.size(); ++j) {
                group.insert(group.begin() + j, units[index]);
                insert_units(units, index + 1, groups);
                group.erase(group.begin() + j);
            }
        }
        groups.push_back({units[index]});
        insert_units(units, index + 1, std::move(groups));
    }
};

}  // namespace

int main() {
    try {
        Allowed allowed;
        for (int k = 1; k <= max_row; ++k) undo_visits(allowed, k, k - 1, {});

        std::string name_line, unit_line, path_line;
        while (std::getline(std::cin, name_line)) {
            const auto name = split(name_line);
            require(name.size() == 1, "expected a single template name");
            require(bool(std::getline(std::cin, unit_line)) &&
                    bool(std::getline(std::cin, path_line)), "incomplete record");
            const auto units = split(unit_line);
            const auto plans = make_plans(units, split(path_line));
            Audit audit{allowed, plans, 0, 0, {}};
            audit.insert_units(units, 0, {});
            std::sort(audit.failures.begin(), audit.failures.end());
            std::cout << name.front() << ' ' << plans.size() << ' '
                      << audit.partitions << ' ' << audit.state_count << ' '
                      << audit.failures.size();
            for (const auto& key : audit.failures) std::cout << ' ' << key;
            std::cout << '\n';
        }
        require(std::cin.eof(), "input read error");
    } catch (const std::exception& e) {
        std::cerr << "inverse: " << e.what() << '\n';
        return 1;
    }
}
