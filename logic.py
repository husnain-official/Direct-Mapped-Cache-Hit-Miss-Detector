'''
*   Project summarized: 
    We input 7 bits, the first 4 bits are the address of a memory location, remaining 3 bits are for the system to check which
    cache lane to compare with. 
    It will extract the last 3 bits, decide which cache lane is being worked on, now if will first see the valid bit inside that lane, 
    if it is false then we give false immediately, else we compare the address stored inside it, if it matches then return true. 
    So, condition becomes: valit_bit AND (input_addr == addr_stored)
    So, this is the general mechanism that should work for 8 cache lanes, after this, we have some more options we can do, regardless of
    it is a HIT or a MISS, we have a LOAD button, that will then overload/write the 'input_addr' inside that cache lane, and turn its valid
    bit to true if it was false before. 
    And finally, we keep a record of how many HITS and MISS has happened so far. 
'''
# Now for the logic in terms of code. 


def option_main_menu():
    '''
    This menu is the first thing to be shown to the user.
    '''
    print(f"\n\n---- Cache-Working-Logic ----")
    print(f"1. Store Address in Cache")
    print(f"2. Check Address in Cache")
    # print(f"3. Delete Address in Cache")  # Not part of project yet, but can be added, equivelent to adding a 0000xxx0, where xxx are the cache lane, 0 is the valid_bit

def validate_option_selected(option:int):
    ''' 
    Return True if a valid option is selected else False
    '''
    if 1 <= option <= 2:
        return True
    return False

def input_address():
    print("Enter 7-BIT Address:")
    addr = input()
    if len(addr) != 7:
            raise NotImplementedError("Strict 7 Bit Address Allowed")
    tag = addr[:4]
    index = addr[4:]
    return tag, index
    
def show_sub_menu(address:str):
    '''
    This will be shown after the HIT or MISS has been shown, and we are giving the option for writing new data into the cache lane. 
    '''
    tag = address[:4]
    index = address[4:]
    print(f"The address entered is TAG-{tag}, INDEX-{index}:  {address}")
    print("1. Enter this address in cache ? ")
    print("2. Continue.")

# It is to be noted in this implementation, the existance of a certain key/index in the dict/cache-lane is equivlent to the valid_bit being TRUE
def main():
    cache_lanes = {}
    hit_count = 0
    miss_count = 0
    while True:
        option_main_menu()
        
        option_chosen = int(input())
        if not validate_option_selected(option_chosen):
            print("[ERROR]  |  Invalid Option Selected")
            continue

        tag, index = input_address()
        
        if option_chosen == 1: 
            if cache_lanes.get(index):
                print(f"Overwriting Data in Cache-Lane{index}")
            cache_lanes[index] = tag

        if option_chosen == 2:
            if ( not cache_lanes.get(index)) or cache_lanes.get(index) != tag:
                miss_count += 1
                print(f"--- MISS [{miss_count}] ---")
            else:
                hit_count += 1
                print(f"--- HIT [{hit_count}] ---")
            show_sub_menu(tag+index)
            to_write:int = int(input())
            if to_write == 1:
                cache_lanes[index] = tag

        
if __name__ == "__main__":
    main()