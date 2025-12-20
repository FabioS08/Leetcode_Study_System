def twoSum(nums, target):
    
        """
        :type nums: List[int]
        :type target: int
        :rtype: List[int]
        """
        
        table = dict()
        
        for i in range(len(nums)):

            table.setdefault(nums[i], i)
            el = target - nums[i]

            idx = table.get(el, None)

            # To address the problem of using the same element twice (e.g. nums = [3, 3], target = 6)
            if el == nums[i] and idx == i:
                idx = None

            if idx != None:
                
                indexes = [i, idx]
                indexes.sort()

                return indexes
                    
print(twoSum([2, 7, 11, 15], 9))