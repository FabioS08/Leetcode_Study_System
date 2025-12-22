# The intuition here is:
#
#   - The Median is the value that divides in two halfs the merged array
#   - Since the two array are sorted take halfs of the elements from both of them 
#     (i.e. cut the arrays in such a way to have leftElemens1 + leftElements2 = half)
#   - Given the sorting nature of the data, we have just to verify that L1 < R2 and 
#     L2 < R1 - If this happens then we have all the elements smaller than the right 
#     part on the left chunk and we can compute the median 
#   - The median is max(L1, L2) if total is ODD, otherwise [max(L1, L2) + min(R1, R2)]/2

class Solution(object):

    def findMedianSortedArrays(self, nums1, nums2):

        """
        :type nums1: List[int]
        :type nums2: List[int]
        :rtype: float
        """
        
        # To be sure nums1 is the smaller array to keep binary search bounds small
        if len(nums1) > len(nums2):
            nums1, nums2 = nums2, nums1

        m, n = len(nums1), len(nums2)
        total = m + n
        
        # This define the left side size (one extra element when the total is odd)
        half = (total + 1) // 2  

        # The cut i can be anywhere from 0...m
        lo, hi = 0, m  

        while lo <= hi:

            i = (lo + hi) // 2      # take i elements from nums1 into the left side
            j = half - i            # take j elements from nums2 into the left side

            # Border values around the cuts (use infinities when cut touches an end)
            L1 = nums1[i - 1] if i > 0 else float("-inf")
            R1 = nums1[i]     if i < m else float("inf")
            L2 = nums2[j - 1] if j > 0 else float("-inf")
            R2 = nums2[j]     if j < n else float("inf")

            # Correct partition found
            if L1 <= R2 and L2 <= R1:

                if total % 2 == 1:
                    return float(max(L1, L2))               # ODD
                
                return (max(L1, L2) + min(R1, R2)) / 2.0    # EVEN

            # Cut in nums1 is too far right -> move left
            if L1 > R2:
                hi = i - 1

            # Cut in nums1 is too far left -> move right
            else:
                lo = i + 1