__attribute__((noinline, used))
int nx809j_fixture_accumulate(const int *values, unsigned int count, unsigned int max_count)
{
    if (values == 0)
        return 0;

    if (count > max_count)
        count = max_count;

    int total = 0;
    for (unsigned int i = 0; i < count; ++i)
        total += values[i];

    return total;
}
