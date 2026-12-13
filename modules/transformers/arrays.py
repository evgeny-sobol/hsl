from modules.ast_nodes import assign_node, block_node, unwrap_tag


class ArraysMixin:
    # Array lifetime: temp by DEFAULT; a leading '&' on the array NAME (after any
    # scope prefix, e.g. `&rivals`, `cty.&rivals`) marks it persistent. The '&'
    # is a compiler marker, stripped before the name is emitted (_var_is_temp /
    # _strip_persist test only the segment after the last '.'). In HoI4 "temp"
    # is decided by the command, not the name, so every operation on a temp
    # array uses the temp command variant (_lifetime_cmd); otherwise add and
    # clear would silently target two different arrays.

    def _element(self, arr, i):
        """`arr^i`: the engine's element access. An index must be a scalar."""
        self._reject_expr(i, f"{arr}[", "]")
        return f"{self._strip_persist(arr)}^{unwrap_tag(i)}"

    # Writing a value by index: arr[i] = val
    def array_assign(self, items):
        arr = self._check_var_name(str(items[0]))
        # items[2] is the EQUAL_OP token, so the value is items[3].
        return self._variable_effect("set_variable", arr, unwrap_tag(items[3]),
                                     target=self._element(arr, items[1]))

    # Reading a value by index: arr[i]
    def array_access(self, items):
        return self._element(self._check_var_name(str(items[0])), items[1])

    # Reading array size: arr[].size()
    def array_size(self, items):
        arr = self._strip_persist(self._check_var_name(str(items[0])))
        return f"{arr}^num"

    # arr[].rand_idx() / arr[].rand(): an intermediate node, finalized by
    # array_rand_assign with the assignment's LHS as the destination variable.
    def array_rand(self, items):
        arr = self._strip_persist(self._check_var_name(str(items[0])))
        method = str(items[1])
        return ("ARRAYRAND", arr, method)

    # var = arr[].rand_idx()  ->  random valid index 0..size-1 into var
    # var = arr[].rand()      ->  random element of arr into var
    def array_rand_assign(self, items):
        var = self._check_var_name(str(items[0]))
        _, arr, method = items[2]
        cmd = self._lifetime_cmd("set_variable_to_random", var)

        if method == "rand_idx":
            # Engine range is half-open [min, max); max=arr^num (=size) yields
            # 0..size-1 exactly - the valid index range, no +1 needed.
            body = f"var={self._strip_persist(var)} min=0 max={arr}^num integer=yes"
            return ("RAW_INLINE", cmd, body)

        # method == "rand": pick a random index into a temp, then read the
        # element arr^idx into the destination variable.
        tmp = f"_hsl_randidx{self._gensym}"
        self._gensym += 1
        idx_call = ("RAW_INLINE", "set_temp_variable_to_random",
                    f"var={tmp} min=0 max={arr}^num integer=yes")
        return [idx_call, self._variable_effect("set_variable", var, f"{arr}^{tmp}")]

    # Array methods: add, erase, remove_at, pop, resize, clear
    def array_method(self, items):
        arr = self._check_var_name(str(items[0]))
        method = str(items[1])
        # An argument in the parentheses arrives as items[2], else None.
        val = unwrap_tag(items[2]) if len(items) > 2 else None
        name = self._strip_persist(arr)

        if method == "add":
            return self._variable_effect("add_to_array", arr, val)
        if method == "clear":
            return self._clear_array(arr)
        if method == "resize":
            # One-arg form resize(N): new elements default to 0 (engine default),
            # so no `value` is emitted. resize(N, V) goes through array_minmax.
            if val is None:
                raise ValueError("resize() needs a size: arr[].resize(n) or arr[].resize(n, v)")
            return ("RAW_INLINE", self._lifetime_cmd("resize_array", arr),
                    f"array={name} size={val}")

        rem_cmd = self._lifetime_cmd("remove_from_array", arr)
        if method == "erase":
            # Remove by VALUE: remove_from_array = { array=name value=v }
            if val is None:
                raise ValueError("erase() needs a value: arr[].erase(v)")
            return ("RAW_INLINE", rem_cmd, f"array={name} value={val}")
        if method == "remove_at":
            # Remove by INDEX: remove_from_array = { array=name index=i }
            if val is None:
                raise ValueError("remove_at() needs an index: arr[].remove_at(i)")
            return ("RAW_INLINE", rem_cmd, f"array={name} index={val}")
        if method == "pop":
            # Remove the LAST element: remove_from_array = { array=name }.
            # Does not return the removed value.
            if val is not None:
                raise ValueError("pop() takes no argument: arr[].pop()")
            return ("RAW_INLINE", rem_cmd, f"array={name}")
        raise ValueError(f"Compilation Error: Unknown array method '.{method}()'")

    def _clear_array(self, arr):
        return assign_node(self._lifetime_cmd("clear_array", arr),
                           self._strip_persist(arr))

    # Clearing an array: arr[] = null
    def clear_arr(self, items):
        return self._clear_array(self._check_var_name(str(items[0])))

    # Two-argument array methods:
    #   arr[].min(value, index) -> find_lowest_in_array
    #   arr[].max(value, index) -> find_highest_in_array
    #   arr[].resize(size, value)
    # For min/max, `value` and `index` are the output variables the engine
    # writes into.
    def array_minmax(self, items):
        arr    = self._check_var_name(str(items[0]))
        method = str(items[1])
        value  = self._strip_persist(str(unwrap_tag(items[2])))
        index  = self._strip_persist(str(unwrap_tag(items[3])))

        if method == "resize":
            return ("RAW_INLINE", self._lifetime_cmd("resize_array", arr),
                    f"array={self._strip_persist(arr)} size={value} value={index}")

        if method == "min":
            cmd = "find_lowest_in_array"
        elif method == "max":
            cmd = "find_highest_in_array"
        else:
            raise ValueError(
                f"Unknown two-argument array method '.{method}()'; expected "
                f"'min', 'max' or 'resize'."
            )

        block_items = [
            assign_node("array", self._strip_persist(arr)),
            assign_node("value", value),
        ]
        # '_' is a throwaway index placeholder - omit the index line entirely.
        if index != "_":
            block_items.append(assign_node("index", index))

        return assign_node(cmd, block_node(block_items))
